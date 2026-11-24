import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '..');
const srcDir = path.join(rootDir, 'src');

// 1. Verify 100% i18n key parity, pure language separation, zero slashes, and banned vocabulary
const en = JSON.parse(fs.readFileSync(path.join(srcDir, 'locales/en.json'), 'utf8'));
const ar = JSON.parse(fs.readFileSync(path.join(srcDir, 'locales/ar-EG.json'), 'utf8'));

const enKeys = Object.keys(en).sort();
const arKeys = Object.keys(ar).sort();
if (JSON.stringify(enKeys) !== JSON.stringify(arKeys)) {
  console.error('FAIL: en.json and ar-EG.json key sets differ!');
  process.exit(1);
}

const arabicRegex = /[\u0600-\u06FF]/;
const latinWordInArRegex = /\b[A-Za-z]{2,}\b/;
const bannedEnRegex = /\b(magic|replace humans|fully hands-off|guaranteed|unlimited|unstoppable|sentient|godlike)\b/i;

for (const k of enKeys) {
  if (arabicRegex.test(en[k])) {
    console.error(`FAIL: Arabic character leaked in en.json key "${k}"`);
    process.exit(1);
  }
  if (bannedEnRegex.test(en[k])) {
    console.error(`FAIL: Banned English hype word in en.json key "${k}"`);
    process.exit(1);
  }
  if (ar[k].includes('بيزنسك')) {
    console.error(`FAIL: Banned Arabic word "بيزنسك" in ar-EG.json key "${k}"`);
    process.exit(1);
  }
  if (ar[k].includes(' / ')) {
    console.error(`FAIL: Bilingual slash string in ar-EG.json key "${k}"`);
    process.exit(1);
  }
  if (latinWordInArRegex.test(ar[k])) {
    console.error(`FAIL: Mixed Latin word "${ar[k]}" in ar-EG.json key "${k}"`);
    process.exit(1);
  }
}

// 2. Scan all .tsx and .css files for physical CSS directional classes and external lh3 images
const physicalCssRegex = /\b(ml-|mr-|pl-|pr-|border-l-|border-r-|text-left|text-right|left-\d|right-\d|left-0|right-0)/g;
const lh3Regex = /lh3\.googleusercontent\.com/i;
const interFontRegex = /font-family[^;]*\bInter\b/;

let physicalCount = 0;
let defectCount = 0;

function walk(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walk(full);
    } else if (/\.(ts|tsx|css)$/.test(entry.name)) {
      const content = fs.readFileSync(full, 'utf8');
      const pMatches = content.match(physicalCssRegex);
      if (pMatches) {
        console.error(`FAIL physical CSS in ${path.relative(rootDir, full)}: ${pMatches.join(', ')}`);
        physicalCount += pMatches.length;
      }
      if (lh3Regex.test(content)) {
        console.error(`FAIL external lh3 image URL in ${path.relative(rootDir, full)}`);
        defectCount += 1;
      }
      if (interFontRegex.test(content)) {
        console.error(`FAIL Inter font reference in ${path.relative(rootDir, full)}`);
        defectCount += 1;
      }
    }
  }
}

walk(srcDir);

if (physicalCount > 0 || defectCount > 0) {
  process.exit(1);
}

console.log(`PASS: i18n parity (${enKeys.length}/${arKeys.length} keys), 0 physical CSS, 0 lh3 URLs, 0 Inter leaks.`);
