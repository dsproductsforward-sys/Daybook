"""When does Drugs@FDA date a document for a product's latest safety labeling change, against the day the labeling
database says it was updated? Run: python -I docdates.py drugsatfda.zip crosscheck.csv
(drugsatfda.zip is FDA's Drugs@FDA data file, https://www.fda.gov/media/89850/download; crosscheck.csv is written
by crosscheck.py.) FDA defines neither date; each is read as the day that source showed the change."""
import zipfile, csv, io, sys, statistics
z = zipfile.ZipFile(sys.argv[1])
docs = list(csv.DictReader(io.StringIO(z.read('ApplicationDocs.txt').decode('latin-1')), delimiter='\t'))
types = {r['ApplicationDocsType_Lookup_ID'].strip(): r['ApplicationDocsType_Lookup_Description'].strip()
         for r in csv.DictReader(io.StringIO(z.read('ApplicationsDocsType_Lookup.txt').decode('latin-1')), delimiter='\t')}
first, letter = {}, {}
for d in docs:
    if d['SubmissionType'].strip() != 'SUPPL': continue
    k = (d['ApplNo'].strip().zfill(6), int(d['SubmissionNo'])); day = d['ApplicationDocsDate'][:10]
    if not day: continue
    first[k] = min(first.get(k, '9999'), day)
    if types.get(d['ApplicationDocsTypeID'].strip()) == 'Letter':
        letter[k] = min(letter.get(k, '9999'), day)
rows = list(csv.DictReader(open(sys.argv[2], encoding='utf8')))
n = both = earlier = same = later = 0; gaps = []; ln = le = 0
for r in rows:
    n += 1
    sup = r['drugsfda_supplement'] or r['supplement']
    try: k = (r['application'].zfill(6), int(sup.split('-')[-1]))
    except ValueError: continue
    if k in first and r['database_updated']:
        both += 1
        earlier += first[k] < r['database_updated']; same += first[k] == r['database_updated']; later += first[k] > r['database_updated']
    if k in letter and r['database_updated']:
        ln += 1; le += letter[k] < r['database_updated']
print("rows", n, "with a Drugs@FDA document date and an update date:", both)
print("earliest document date before the labeling database's update date:", earlier, f"{100*earlier/both:.1f}%", "same day", same, "later", later)
print("letter date before update date:", le, "of", ln, f"{100*le/ln:.1f}%")
