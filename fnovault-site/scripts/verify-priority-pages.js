import { readFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const DIST_DIR = join(__dirname, '..', 'dist');

const PRIORITY_PAGES = [
  { path: 'index.html', url: 'https://fnotax.com/' },
  { path: 'fno-tax/index.html', url: 'https://fnotax.com/fno-tax/' },
  { path: 'fno-loss/index.html', url: 'https://fnotax.com/fno-loss/' },
  { path: 'fno-tax-audit/index.html', url: 'https://fnotax.com/fno-tax-audit/' },
  { path: 'fno-turnover/index.html', url: 'https://fnotax.com/fno-turnover/' },
  { path: 'itr-3-for-traders/index.html', url: 'https://fnotax.com/itr-3-for-traders/' },
];

function verifyPage({ path, url }) {
  const fullPath = join(DIST_DIR, path);
  if (!existsSync(fullPath)) {
    console.error(`❌ Page not found in dist: ${path}`);
    return false;
  }

  const html = readFileSync(fullPath, 'utf8');
  let ok = true;
  console.log(`\nChecking ${url}...`);

  // 1. Verify robots noindex
  if (html.includes('robots') && html.includes('noindex')) {
    const robotsMatch = html.match(/<meta\s+name=["']robots["']\s+content=["']([^"']+)["']/i);
    if (robotsMatch && robotsMatch[1].includes('noindex')) {
      console.error(`❌ Found noindex tag: ${robotsMatch[0]}`);
      ok = false;
    }
  } else {
    console.log('✅ No noindex tags found');
  }

  // 2. Verify canonical tag
  const canonicalMatch = html.match(/<link\s+rel=["']canonical["']\s+href=["']([^"']+)["']/i);
  if (canonicalMatch) {
    const canonicalUrl = canonicalMatch[1];
    if (canonicalUrl === url) {
      console.log(`✅ Canonical URL matches: ${canonicalUrl}`);
    } else {
      console.error(`❌ Canonical URL mismatch: expected "${url}", got "${canonicalUrl}"`);
      ok = false;
    }
  } else {
    console.error('❌ Missing canonical link tag');
    ok = false;
  }

  // 3. Verify JSON-LD Schema
  const schemaMatches = [...html.matchAll(/<script\s+type=["']application\/ld\+json["']>([\s\S]*?)<\/script>/gi)];
  if (schemaMatches.length > 0) {
    console.log(`✅ Found ${schemaMatches.length} JSON-LD schema blocks`);
    for (const match of schemaMatches) {
      try {
        const json = JSON.parse(match[1].trim());
        console.log(`   - Schema type: ${json['@type'] || json['@graph']?.[0]?.['@type'] || 'unknown'}`);
      } catch (e) {
        console.error('❌ Invalid JSON in schema block:', e.message);
        ok = false;
      }
    }
  } else {
    console.warn('⚠️ No JSON-LD schema blocks found on this page');
  }

  return ok;
}

function main() {
  console.log('=== PRE-FLIGHT INDEXABILITY CHECK ===');
  let allOk = true;
  for (const page of PRIORITY_PAGES) {
    if (!verifyPage(page)) {
      allOk = false;
    }
  }
  
  if (allOk) {
    console.log('\n🎉 ALL PRIORITY PAGES PASSED PRE-FLIGHT CHECKS!');
  } else {
    console.error('\n❌ SOME PAGES HAVE ISSUES. PLEASE REVIEW ERRORS ABOVE.');
  }
}

main();
