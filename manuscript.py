"""Build source captions from the reading labels in study.md.

The same reading can contain multiple works. Use an explicit citation for
each exception, in the order of the extracts in that reading.
"""
import re
from html import escape
from lxml import html

BH = 'Bhāgavata Purāṇa'
SS = 'Sūrya Siddhānta'
VS = 'Vaiśeṣika Sūtra'
BR = 'Bṛhadāraṇyaka Upaniṣad'
AV = 'Atharvaveda · Śaunaka'
SV = 'Śvetāśvatara Upaniṣad'
PD = 'Praśastapāda · Padārthadharmasaṃgraha'
DIPIKA = ('Annambhaṭṭa · Dīpikā', 'On the Tarkasaṃgraha · Air and atomic combination')

# The hierarchy depends on the work. Numeric labels come from the cited edition.
numbered = {}
def register(keys, title, fields):
    for n in keys:
        numbered[n] = (title, fields.split())

register([1], SV, 'Chapter Verse')
register([2,3,4,5], 'Kaṭha Upaniṣad', 'Chapter Vallī Verse')
register([6], 'Mahābhārata · Āraṇyakaparvan', 'Book Chapter Verse')
register([7], 'Bṛhat Saṃhitā · Pratimālakṣaṇa', 'Chapter Verse')
register([8,9], 'Brahmāṇḍa Purāṇa · Uttarabhāga', 'Part Chapter Verse')
register([10,11,12], VS, 'Chapter Section Sūtra')
register([14,15,16,20,21,22,39,54], BH, 'Canto Chapter Verse')
register([*range(25,34),40,41,46], SS, 'Chapter Verse')
register([35], 'Ṛgveda', 'Maṇḍala Hymn Verse')
register([38], 'Viṣṇu Purāṇa', 'Book Chapter Verse')
register([42], AV, 'Book Hymn Verse')
register([44], 'Bhagavad Gītā', 'Chapter Verse')
register([56], 'Yoga Vāsiṣṭha · Utpattiprakaraṇa', 'Book Chapter Verse')

# A dash in the numbering of a citation can denote a range. Preserve variant
# numberings, prose designations and commentary attributions as such.
special = {
  13: [('Yoga Sūtra', 'Pāda 3 · Sūtra 52'), ('Yogabhāṣya', 'On Yoga Sūtra 3.52 · Extract')],
  18: [('Jīva Gosvāmī · Krama-sandarbha', 'On Bhāgavata 3.11.4 · '+x)
       for x in ('Small crossing','Annual crossing','Alternative reading')]
      + [('Jīva Gosvāmī · Krama-sandarbha', 'On Bhāgavata 3.11.5')],
  19: [('Śrīdhara · Bhāvārtha-dīpikā', 'Bhāgavata 5.21.1 · Introductory stanza')],
  23: [('Jīva Gosvāmī · Krama-sandarbha', 'On Bhāgavata 5.21.12 · '+x)
       for x in ('Path','Line of sight','Shadow')],
  24: [(BH,'Canto 10 · Chapter 50 · Verse 49 or 50 by edition'),
       ('Dvārakā metrology','Commentary on Bhāgavata 10.50.50 · Quoted rule 1'),
       ('Dvārakā metrology','Commentary on Bhāgavata 10.50.50 · Quoted rule 2')],
  34: [(SS,'Commentary on 3.1–4 · Gnomon subdivisions'),
       (SS,'Commentary on 3.21 · Noon triangle'),
       ('Siddhānta Śiromaṇi','Chaturvedi edition · Parallel explanation')],
  36: [('Śatapatha Brāhmaṇa','4.6.2.1 · Prose extract'),
       ('Aitareya Brāhmaṇa','4.18 · Prose extract'),('Aitareya Brāhmaṇa','4.18 · Later clause')],
  37: [('Vedāṅga Jyotiṣa','Ṛg recension · Verse 7 / Yajus · Verse 8'),
       ('Vedāṅga Jyotiṣa','Ṛg recension · Verse 31 / Yajus · Verse 23')],
  43: [(BR,'3.7.2 · Yājñavalkya’s answer · Prose extract')],
  45: [(BH,'Canto 11 · Chapter 12 · Verse 21'),('Brahma-saṃhitā','Chapter 5 · Verse 35')],
  47: [(AV,'Book 10 · Hymn 7 · Verses 35 and 42 · Extracts'),
       (AV,'Book 10 · Hymn 8 · Verse 2'),(AV,'Book 10 · Hymn 8 · Verse 25'),
       (AV,'10.8.37–38 · Selected words from the padapāṭha'),
       ('Kṣemakaraṇadāsa Trivedī','Glosses on Atharvaveda 10.8.25 and 37 · Extracts')],
  48: [('Atharvaveda · Paippalāda','16.103.2 · Saṃhitā spelling'),
       ('Atharvaveda · Paippalāda','16.103.10 · Second half'),(SV,'Chapter 5 · Verse 8')],
  49: [('Ṛgveda','Maṇḍala 1 · Hymn 164 · Verse 5')],
  50: [(BR,'3.7.7 · Selected clauses'),(BR,'3.8.7, 3.8.8 and 3.8.11 · Dialogue extracts'),
       ('Śaṅkara · Bṛhadāraṇyaka Bhāṣya','On 3.8.8 · Extract')],
  51: [('Muṇḍaka Upaniṣad','2.2.2 · Opening'),('Muṇḍaka Upaniṣad','2.2.5'),
       ('Śaṅkara · Upaniṣad commentaries','On Muṇḍaka 2.2.2 and Kaṭha 1.2.20')],
  52: [('Mahābhārata · Śāntiparvan','Book 12 · Chapter 47 · '+v) for v in ('Verses 12–13','Verse 15')],
  53: [('Liṅga Purāṇa · Uttarabhāga','Chapter 16 · Verse 13'),
       ('Śiva Purāṇa · Śatarudrasaṃhitā','Chapter 2 · Verse 2')],
  55: [(BH,'Canto 11 · Chapter 24 · Verse 6'),
       ('Śrīdhara and Jīva Gosvāmin','Bhāvārtha-dīpikā and Krama-sandarbha on 11.24.6 · Extracts'),
       ('Madhva · Bhāgavata-tātparya','Stanza quoted on 11.24.2–7')],
  59: [(VS,'Chapter 5 · Section 2 · Sūtra 13'),(PD,'§5 · Creation · Extract')],
  60: [(PD,'§8.9 · Definition and example · Extracts')],
  61: [(PD,'§8.10 · Disjunction · Selected clauses'),(PD,'§12 · Inherence · Opening definition')],
  62: [('Annambhaṭṭa · Tarkasaṃgraha','Three causes and the example of cloth · Selected clauses'),
       ('Annambhaṭṭa · Dīpikā','Production and destruction · Extracts')],
  63: [('Nyāya Sūtra and Vātsyāyana’s Bhāṣya','2.1.35 · Sūtra and commentary'),
       ('Praśastapāda and Annambhaṭṭa','Padārthadharmasaṃgraha §8.20 and Tarkasaṃgraha · Adhesion')],
  64: [('Śatapatha Brāhmaṇa','Kāṇva 11.2.3.9 · Parallel in Mādhyandina 8.7.3.10'),
       ('Viṣṇu Purāṇa','1.2.52–54 · Two half-verses'),
       (BH,'3.26.43 and 3.26.50 · Openings'),('Vāyu Purāṇa · Uttarārdha','Chapter 39 · Verse 119')],
  65: [('Śrīdhara Svāmin','On Bhāgavata 3.11.1 and 5 · Extracts'),
       ('Madhva on Bhāgavata 3.11.1','Fragments attributed to Tattvaviveka'),
       (BH,'Canto 5 · Chapter 12 · Verse 9')],
  66: [('Brahma Sūtra','Chapter 2 · Pāda 2 · Sūtras 12–13'),
       ('Śaṅkara · Brahma Sūtra Bhāṣya','On 2.2.12 and 2.2.13 · Extracts')],
  67: [('Āryabhaṭīya','Pāda 2 · Gaṇitapāda · Verse 10')],
  68: [('Brāhmasphuṭasiddhānta','Chapter 12 · Verse 40')],
  69: [('Siddhāntaśekhara','Vyaktagaṇitādhyāya · Verse 35')],
  70: [('Līlāvatī','Circle section · Verse 199 in the Hyderabad edition')],
  71: [('Tiloyapaṇṇattī','Book IV · Verse 50')],
  72: [('Mādhava tradition','Circumference stanza · Transmitted by later authors')],
  73: [('Kriyākramakarī','Mādhava’s series · Opening stanza of the rule')],
  74: [('Nīlakaṇṭha · Āryabhaṭīyabhāṣya','On Gaṇitapāda 10 · Prose extract')],
  75: [('Yuktibhāṣā','Chapter 6 · Malayalam prose extract')],
}

def citation(n, ordinal, label):
    if n in special:
        return special[n][ordinal]
    if n in (57,58):
        return VS, label
    if n == 17:
        return 'Bhāgavata Purāṇa · Bhāvārtha-dīpikā', label
    if n == 21 and label.startswith('Śrīdhara'):
        return BH, label
    if n == 39 and label.startswith('Śrīdhara'):
        return 'Śrīdhara on Bhāgavata 5.21.4', label.split(', ',1)[1].capitalize()
    if n == 40 and label.startswith('Comment'):
        return SS,'Commentary on Chapter 3 · Verse 20'
    title, fields = numbered[n]
    ref, _, topic = label.partition(' · ')
    nums = ref.split('.')
    assert len(nums)==len(fields) and all(i.isdigit() for i in nums), (n,label)
    parts = [f'{field} {i}' for field,i in zip(fields,nums)]
    if topic:parts.append(topic)
    return title, ' · '.join(parts)


def prepare_leaves(doc):
    """Move standalone labels into figure captions, preserving their links."""
    seen = {}
    leaves = {}
    for quote in doc.xpath('./blockquote[@lang]'):
        format_lines(quote)
        parent = quote.xpath('preceding-sibling::h2[1]/@id')[0]
        prev = quote.getprevious()
        links = []
        label = ''
        if parent == 'sanskrit':
            key = quote.xpath('preceding-sibling::h4[1]/@id')[0]
            n = int(key[1:])
            ordinal = seen.get(n, 0)
            seen[n] = ordinal + 1
            if prev.tag == 'p' and len(prev) == 1 and prev[0].tag == 'strong':
                label = prev.text_content().strip()
                assert label == prev[0].text_content().strip()
                links = prev.xpath('.//a/@href')
                doc.remove(prev)
            title, ref = citation(n, ordinal, label)
        else:
            assert parent == 'dyad' and 'द्व्यणुकमुत्पद्यते' in quote.text_content()
            title, ref = DIPIKA
        assert title and ref
        ref = escape(ref)
        if links:
            # The two parallel citations in A64 each have a different destination.
            parts = re.split(r'( · Parallel in | and )', ref) if len(links)>1 else [ref]
            assert len(parts)==2*len(links)-1
            for i,url in enumerate(links):
                parts[2*i] = (f'<a target="_blank" rel="noopener noreferrer" href="{escape(url)}">'
                              f'{parts[2*i]}</a>')
            ref = ''.join(parts)
        # Retain the original dotted reference for full-text searches.
        alias = f' data-citation="{escape(label)}"' if label else ''
        leaves[quote] = (f'<figure class="leaf"{alias}><figcaption>'
                         f'<strong>{escape(title)}</strong> <span>{ref}</span>'
                         '</figcaption>')
    assert set(seen) == set(range(1,76))
    for n,refs in special.items():
        assert seen[n] == len(refs), n
    return leaves


# Keep closing marks, including a numbered colophon, on the preceding word.
# Inline spans preserve the original spaces for copying and searching.
end_mark = re.compile(r'\S+(?: +(?:[।॥…]|[०-९.]+)(?=\s|$))+')

def format_lines(quote):
    for p in quote.findall('p'):
        if any(child.tag != 'br' for child in p):
            continue
        source = p.text_content()
        lines = [p.text or ''] + [br.tail or '' for br in p]
        del p[:]
        p.text = None
        for text in lines:
            line = html.Element('span', {'class': 'source-line'})
            p.append(line)
            start = 0
            for match in end_mark.finditer(text):
                if len(line):
                    line[-1].tail = text[start:match.start()]
                else:
                    line.text = text[:match.start()]
                mark = html.Element('span', {'class': 'with-mark'})
                mark.text = match.group()
                line.append(mark)
                start = match.end()
            if len(line):
                line[-1].tail = text[start:]
            else:
                line.text = text
        assert source == p.text_content()
