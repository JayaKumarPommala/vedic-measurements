"""Offline check of the projected Jiva hypothesis. Run with Python 3.9+.
Use --daily for every 2026 noon, --plot to draw a chart (requires matplotlib).
A shadow tip here means the point projected along the centre of the Sun.
Level plane, vertical rod, no refraction, parallax, optical blur or local terrain.
The proxy assumes a common angula, an additional hypothesis.
Sources
* Surya Siddhanta 3.1-5, 3.17-25, 3.32-37 and commentary
  https://www.csu-lucknow.edu.in/e-books/suryasiddhant/p81.html
* Bhagavata Purana 3.11.4-10 with Jiva on 3.11.4-5, 60 nadikas per day
  https://vishvasa.github.io/purANam_vaiShNavam/bhAgavatam/gauDIya-prastutiH/03/11_Ayur-varNanam/
* Brhatsamhita 57.1-2 (58 in other editions), Svetasvatara Upanisad 5.9
  https://sanskritdocuments.org/doc_z_misc_sociology_astrology/varbrhs.pdf
  https://heritage.iitk.ac.in/SVU/section/406/read
* Ved Shala coordinates https://www.wikidata.org/wiki/Q24939895
* US Naval Observatory https://aa.usno.navy.mil/faq/sun_approx
  Approximate Sun around 2000, solar coordinates accurate to about one arcminute.
* Yojana models: Surya Siddhanta 1.59-60, Brahmanda Uttara 2.121-126,
  Laghu Vaisnava Tosani on Bhagavata 10.50.50. Earth radii from NASA Earth Fact Sheet.
"""
from datetime import datetime, timedelta
from math import radians, degrees, sin, cos, tan, atan, asin, acos, atan2, hypot, pi, sqrt
import sys

LAT = radians(23 + 10/60 + 17/3600)
LON = 75 + 45/60 + 59/3600
C, S = cos(LAT), sin(LAT)
N = 2*3*3*100*3*3*3*5*15*15*60
DIGITS_PER_PROXY_DENOM = 8**4*100**2
ANGLE = 2*pi/N
K = 12 * ANGLE * DIGITS_PER_PROXY_DENOM
J = [a*1e6/DIGITS_PER_PROXY_DENOM for a in (17.63,19.05)]  # nm
START = datetime(2026, 1, 1)  # all local datetimes use IST
EPOCH = datetime(2000, 1, 1, 17, 30)  # J2000 noon UT in IST

def static_ratio(decl_deg, hours=0):
    """Analytic derivative for fixed declination per normalized turn."""
    d, h = radians(decl_deg), radians(15*hours)
    u = C*cos(d)*cos(h)+S*sin(d)
    if u <= 0:
        raise ValueError('Sun below horizon')
    return K*cos(d)*hypot(C*cos(d)+S*sin(d)*cos(h), sin(d)*sin(h))/u**2

def solar(t):
    """Return hour angle and declination in radians. USNO short solar series."""
    D = (t-EPOCH).total_seconds()/86400
    g = radians((357.529 + .98560028*D)%360)
    q = (280.459 + .98564736*D)%360
    L = radians(q + 1.915*sin(g) + .020*sin(2*g))
    e = radians(23.439 - .00000036*D)
    ra = degrees(atan2(cos(e)*sin(L),cos(L)))
    eq = (q-ra+180)%360-180
    h = (t - t.replace(hour=12,minute=0,second=0,microsecond=0)).total_seconds()/240
    return radians(h + LON - 82.5 + eq), asin(sin(e)*sin(L))

def xy(t):
    h,d = solar(t)
    u = S*sin(d)+C*cos(d)*cos(h)
    if u <= 0:
        raise ValueError('Sun below horizon')
    return cos(d)*sin(h)/u, (S*cos(d)*cos(h)-C*sin(d))/u

def ratio(t, half=2):
    # Central difference in units of rod heights/second. Avoid subtracting
    # two nearly identical Julian dates only 26 microseconds apart.
    dt = timedelta(seconds=half)
    a,b = xy(t-dt)
    x,y = xy(t+dt)
    return hypot(x-a,y-b)/(2*half) * (86400/N)*12*DIGITS_PER_PROXY_DENOM

def transit(day):
    t=day.replace(hour=12,minute=0,second=0,microsecond=0)
    for _ in range(5):
        t -= timedelta(seconds=240*degrees(solar(t)[0]))
    return t

def root(a,b):
    assert (ratio(a)-1)*(ratio(b)-1) < 0
    rising = ratio(a)<1
    while (b-a).total_seconds()>.05:
        mid=a+(b-a)/2
        if (ratio(mid)<1)==rising:
            a=mid
        else:
            b=mid
    return a+(b-a)/2

def scan(t):
    # Bracket roots in central 8 hours, always above horizon here.
    # Use 5-minute sampling and then bisection.
    times=[t+timedelta(minutes=i) for i in range(-240,241,5)]
    values=[ratio(z)-1 for z in times]
    return [root(times[i],times[i+1]) for i in range(len(times)-1)
            if values[i]*values[i+1]<0]

def chart(ts,rs):
    import matplotlib.pyplot as plt
    import matplotlib.dates as md
    from matplotlib.ticker import PercentFormatter
    fig,ax=plt.subplots(figsize=(10.8,5.1))
    fig.subplots_adjust(left=.09,right=.97,top=.79,bottom=.21)
    fig.text(.09,.91,'Ujjain’s noon shadow changes with the seasons',
             color='#132e43',fontsize=17,weight='bold')
    fig.text(.09,.84,'Shadow-tip travel relative to the hair-tip proxy   /   Solar noon, 2026',
             fontsize=12,color='#46586c')
    ax.set_xlim(START,datetime(2027,1,1))
    ax.set_ylim(-.17,.32)
    ax.axhline(0,color='#244156',lw=1.25)
    y=[v-1 for v in rs]
    ax.plot(ts,y,color='#136f76',lw=2.6)
    for above,color in [(True,'#b1ded8'),(False,'#ffdbb5')]:
        ax.fill_between(ts,y,0,where=[(v>=0)==above for v in y],color=color,
                        interpolate=True,alpha=.7)
    for i in range(1,len(y)):
        if y[i-1]*y[i]<0:
            x=ts[i-1]+(ts[i]-ts[i-1])*(-y[i-1]/(y[i]-y[i-1]))
            ax.scatter([x],[0],s=36,color='#12304a',zorder=5)
            ax.annotate(ts[i-1].strftime('%b %d')+'–'+ts[i].strftime('%d'),(x,0),
                        xytext=(42 if i<160 else -42,13),textcoords='offset points',ha='center',weight='bold')
    ax.text(datetime(2026,6,21),-.157,'June minimum',ha='center',fontsize=10)
    ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    ax.xaxis.set_major_locator(md.MonthLocator(bymonthday=15))
    ax.xaxis.set_major_formatter(md.DateFormatter('%b'))
    ax.grid(axis='y',alpha=.2)
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.tick_params(length=0,pad=6,colors='#334b62')
    fig.text(.09,.066,'Zero marks equality. Each point uses the centre of the Sun, a vertical 12-division rod and a shared digit scale.',fontsize=10,color='#46586c')
    fig.text(.09,.024,'USNO approximate solar coordinates. The line interpolates between daily noon values.',fontsize=9,color='#46586c')
    fig.savefig('Ujjain_Shadow.png',dpi=165)

if __name__=='__main__':
    print('Counts, microseconds, K, proxy nm',N,86400e6/N,K,J)
    print('Equinox noon length in digits',12*tan(LAT))
    print('Noon equality declination and equinox equality latitude',degrees(atan((K-C)/S)),degrees(acos(K)))
    for d in [-24,-23.436,0,degrees(LAT),23.436,24]:
        r=static_ratio(d)
        assert abs(r-K/(C+S*tan(radians(d))))<1e-12
        print('Declination, noon ratio, projected nm, ratio at +1h, +2h',d,r,[j*r for j in J],static_ratio(d,1),static_ratio(d,2))
    ts=[transit(START+timedelta(days=i)) for i in range(365)]
    rs=[ratio(t) for t in ts]
    print('Check changing derivative step from 2 to 5 seconds',max(abs(r-ratio(t,5)) for t,r in zip(ts,rs)))
    print('Noon counts below / above',sum(r<1 for r in rs),sum(r>1 for r in rs))
    print('Days within 1%, 0.1%, 0.01%',*[sum(abs(r-1)<tol for r in rs) for tol in [.01,.001,.0001]])
    dates=[scan(t) for t in ts]
    print('Days with two central crossings',sum(len(x)==2 for x in dates))
    print('Minimum, maximum, nearest and selected dates. Time IST, declination, ratio, crossings')
    for i,(t,r) in enumerate(zip(ts,rs)):
        if ('--daily' in sys.argv or r in [min(rs),max(rs),min(rs,key=lambda v:abs(v-1))]
            or (t.month,t.day) in [(3,20),(6,21),(9,23),(12,21),(12,18)]
            or any((r-1)*(rs[j]-1)<0 for j in (i-1,(i+1)%len(rs)))):
            print(t.strftime('%F %H:%M:%S'),round(degrees(solar(t)[1]),6),round(r,8),*[z.strftime('%H:%M:%S') for z in dates[i]])
    print('SS mean diameter, equatorial diameter, equatorial circumference in km per yojana')
    print(6371/800,6378.137/800,6378.137*pi/(800*sqrt(10)))
    for a in [17.63,19.05]:
        print('Digit mm, Dvaraka and Brahmanda km',a,144*4000*a/1e6,96*8000*a/1e6)
    if '--plot' in sys.argv: chart(ts,rs)
