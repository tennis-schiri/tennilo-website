import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root=path.resolve(import.meta.dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const german=read('public/index.html');
const english=read('public/en/index.html');
const css=read('public/assets/professional-home.css');
const js=read('public/assets/site-interactions.js');
const manifest=new Set(read('deploy-files.txt').trim().split(/\r?\n/));
const pages=[
 ['public/index.html','de','https://tennilo.de/'],
 ['public/en/index.html','en','https://tennilo.de/en/'],
 ['public/impressum.html','de','https://tennilo.de/impressum.html'],
 ['public/en/imprint.html','en','https://tennilo.de/en/imprint.html'],
 ['public/datenschutz.html','de','https://tennilo.de/datenschutz.html'],
 ['public/en/privacy.html','en','https://tennilo.de/en/privacy.html'],
 ['public/score/index.html','de','https://tennilo.de/score/'],
 ['public/en/score/index.html','en','https://tennilo.de/en/score/'],
 ['public/clubdisplay/index.html','de','https://tennilo.de/clubdisplay/'],
 ['public/en/clubdisplay/index.html','en','https://tennilo.de/en/clubdisplay/'],
 ['public/tournament/index.html','de','https://tennilo.de/tournament/'],
 ['public/en/tournament/index.html','en','https://tennilo.de/en/tournament/'],
 ['public/umpire/index.html','de','https://tennilo.de/umpire/'],
 ['public/en/umpire/index.html','en','https://tennilo.de/en/umpire/'],
 ['public/updates/index.html','de','https://tennilo.de/updates/'],
 ['public/en/updates/index.html','en','https://tennilo.de/en/updates/']
];

test('DE/EN pages have correct canonical links and hreflang',()=>{
 for(const [file,lang,canonical] of pages){
  const html=read(file);
  assert.ok(html.includes('<html lang="'+lang+'">'),file);
  assert.ok(html.includes('<link rel="canonical" href="'+canonical+'">'),file);
  assert.match(html,/<link rel="alternate" hreflang="de"/);
  assert.match(html,/<link rel="alternate" hreflang="en"/);
  assert.ok(manifest.has(file),'Missing from FTPS manifest: '+file);
 }
 assert.match(german,/href="\/en\/" lang="en"/);
 assert.match(english,/href="\/" lang="de"/);
 assert.match(german,/href="\/" lang="de" hreflang="de" aria-current="page"/);
 assert.match(english,/href="\/en\/" lang="en" hreflang="en" aria-current="page"/);
});

test('English version fully represents the professional TENNILO homepage',()=>{
 const ids=page=>[...page.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
 assert.deepEqual(ids(german),ids(english),'German and English IDs must match');
 for(const value of ['Digital tools for better tennis.','Four products.','Tournament','Umpire','Founders'])assert.ok(english.includes(value),value);
 assert.match(english,/action="\/newsletter\.php"/);
 assert.ok(english.includes('href="/en/founders/"'));
 assert.equal((english.match(/<form\b/g)||[]).length,1);
 assert.equal((english.match(/name="lang" value="en"/g)||[]).length,1);
 assert.match(english,/href="\/en\/privacy\.html#newsletter-datenschutz"/);
 assert.ok(read('public/en/founders/index.html').includes('/en/privacy.html#founders-datenschutz'));
 for(const match of english.matchAll(/href="#([^"]+)"/g))assert.ok(ids(english).includes(match[1]),match[1]);
 assert.doesNotMatch(english,/app\.tennis-schiri\.de|testseite|test-site/);
});

test('English legal content remains complete',()=>{
 const dePrivacy=read('public/datenschutz.html');
 const enPrivacy=read('public/en/privacy.html');
 assert.equal((dePrivacy.match(/<section\b/g)||[]).length,(enPrivacy.match(/<section\b/g)||[]).length);
 for(const value of ['Controller','Server logs','Hosting','Cookies','Founders waitlist','Your rights','14 days','24 hours','id="founders-datenschutz"','id="newsletter-datenschutz"'])assert.ok(enPrivacy.includes(value),value);
 const imprint=read('public/en/imprint.html');
 for(const value of ['Michael Wiedeck','15366 Neuenhagen','Section 5','TENNILO Score','TENNILO Tournament','TENNILO Umpire'])assert.ok(imprint.includes(value),value);
 assert.match(imprint,/href="\/en\/privacy\.html"/);
});

test('Mobile language switching, navigation and assets are present',()=>{
 assert.match(css,/@media\(max-width:680px\)/);
 assert.match(css,/\.tc-languages a\[aria-current="page"\]/);
 assert.match(js,/document\.documentElement\.lang/);
 assert.match(js,/english\?'Open menu':'Menü öffnen'/);
 assert.match(js,/min-width: 1181px/);
 for(const asset of [...english.matchAll(/(?:href|src)="(\/assets\/[^"?]+|\/favicon\.png)/g)].map(x=>x[1])){
  assert.ok(fs.existsSync(path.join(root,'public'+asset)),asset);
  assert.ok(manifest.has('public'+asset),asset);
 }
 const sitemap=read('public/sitemap.xml');
 for(const [,,url] of pages)assert.ok(sitemap.includes('<loc>'+url+'</loc>'),url);
});


test('MW design credit is included on both landing pages and all legal pages',()=>{
 for(const [file,lang] of pages.map(([file,lang])=>[file,lang])){
  const html=read(file);
  assert.match(html,/<a class="tc-mw-credit" href="https:\/\/wiedeck\.de\/"/,file);
  assert.ok(html.includes('src="/assets/mw-symbol-light.png"'),file);
  assert.ok(html.includes('src="/assets/mw-symbol-dark.png"'),file);
  assert.ok(!html.includes('tc-mw-credit-mark'),'Fake MW lettering must not remain');
  assert.match(html,/footer-credit\.css\?v=[a-zA-Z0-9._-]+/,file);
  assert.ok(html.includes(lang==='de'?'Webdesign und Entwicklung':'Web design and development'),file);
 }
 assert.ok(manifest.has('public/assets/footer-credit.css'));
 const credit=read('public/assets/footer-credit.css');
 assert.match(credit,/\.tc-footer \.tc-mw-credit-row/);
 assert.match(credit,/\.site-footer \.tc-mw-credit-row/);
 assert.match(credit,/html\[data-theme="dark"\]/);
 assert.ok(manifest.has('public/assets/mw-symbol-light.png'));
 assert.ok(manifest.has('public/assets/mw-symbol-dark.png'));
 for(const variant of ['light','dark']){
  const file=path.join(root,'public/assets/mw-symbol-'+variant+'.png');
  const image=fs.readFileSync(file);
  assert.ok(image.length>1000,variant);
  assert.equal(image.subarray(1,4).toString(),'PNG');
  assert.equal(image.readUInt32BE(16),650);
  assert.equal(image.readUInt32BE(20),246);
  assert.equal(image.readUInt8(25),6,'MW PNG must include alpha');
 }
});


test('Professional product links stay within their correct language',()=>{
 assert.match(german,/href="\/clubdisplay\/"/);
 assert.match(english,/href="\/en\/clubdisplay\/"/);
 for(const slug of ['score','clubdisplay','tournament','umpire']){
  assert.ok(german.includes('href="/'+slug+'/"'));
  assert.ok(english.includes('href="/en/'+slug+'/"'));
 }
 assert.ok(german.includes('href="/updates/"'));
 assert.ok(english.includes('href="/en/updates/"'));
});

test('Score support is localized, linked, and covered by app privacy information',()=>{
 const sitemap=read('public/sitemap.xml');
 for(const lang of ['de','en']){
  const prefix=lang==='en'?'/en':'';
  const base='public'+prefix;
  const url=prefix+'/score/support/';
  const file=base+'/score/support/index.html';
  const privacyPath=lang==='en'?'/en/privacy.html':'/datenschutz.html';
  const support=read(file);
  const privacy=read('public'+privacyPath);
  assert.ok(manifest.has(file),file);
  assert.ok(support.includes('<html lang="'+lang+'">'));
  assert.ok(support.includes('rel="canonical" href="https://tennilo.de'+url+'"'));
  assert.ok(support.includes('href="/score/support/"')&&support.includes('href="/en/score/support/"'));
  assert.ok(support.includes('mailto:michael@wiedeck.de'));
  assert.ok(support.includes('tel:+491723064328')&&support.includes('id="faq"'));
  assert.ok(support.includes('href="'+privacyPath+'#tennilo-score"'));
  assert.ok(privacy.includes('id="tennilo-score"')&&privacy.includes('WatchConnectivity')&&privacy.includes('href="'+url+'"'));
  assert.ok(read(base+'/score/index.html').includes('href="'+url+'"'));
  assert.ok(read(base+'/index.html').includes('href="'+url+'"'));
  assert.ok(sitemap.includes('<loc>https://tennilo.de'+url+'</loc>'));
 }
});
