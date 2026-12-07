"""Small Library of Congress JSON helper with retries (loc.gov can be slow or rate-limit)."""
import json, time, urllib.request, urllib.parse, sys
UAS = ['Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0',
       'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36']

def get(url, tries=4, timeout=90, raw=False):
    last = None
    for i in range(tries):
        for ua in UAS:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': ua}), timeout=timeout) as r:
                    b = r.read()
                    return b if raw else json.loads(b)
            except Exception as e:
                last = e
        time.sleep(5 * (i + 1))
    raise RuntimeError('%s: %s' % (url, last))

def search(q, c=25, extra=''):
    u = 'https://www.loc.gov/maps/?' + urllib.parse.urlencode({'q': q, 'fo': 'json', 'c': c}) + '&fa=online-format:image' + extra
    return get(u)['results']

def item(item_id):
    return get('https://www.loc.gov/item/%s/?fo=json' % item_id)

if __name__ == '__main__':
    for r in search(' '.join(sys.argv[1:])):
        print(r.get('id'), '|', (r.get('title') or '')[:90], '|', r.get('date'))
