#!/usr/bin/env node
/**
 * explainer-video · scripts/build-readmes.mjs
 * Generates the high-converting, SEO-optimized 9-language README suite:
 *   README.md, README.en.md, README.zh-CN.md, README.ja.md, README.ko.md,
 *   README.fr.md, README.pt-BR.md, README.tr.md, README.id.md, README.es.md
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { loadAllStyles, groupByStation } from "./build-catalog.mjs";
import { LOCALES, SITE_PACKS, README_PACKS } from "./i18n-packs.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");
const PAGES_ASSET_BASE = "https://kaomei.github.io/explainer-video";

function escapeHtml(value) {
  return value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function buildThemedPicture(darkUrl, lightUrl, alt) {
  return `<picture>\n    <source media="(prefers-color-scheme: dark)" srcset="${darkUrl}" />\n    <source media="(prefers-color-scheme: light)" srcset="${lightUrl}" />\n    <img src="${lightUrl}" width="100%" alt="${alt}" />\n  </picture>`;
}

function buildLangBar(activeLocale) {
  return LOCALES.map((l) => {
    const file = l.code === "en" ? "README.md" : `README.${l.code}.md`;
    return l.code === activeLocale ? `**${l.label}**` : `[${l.label}](${file})`;
  }).join(" · ");
}

function buildStyleGrid(stylesList, locale, galleryUrl) {
  const useZh = locale === "zh-CN";
  let html = `<table width="100%">\n`;
  for (let i = 0; i < stylesList.length; i += 2) {
    html += `  <tr>\n`;
    for (let k = i; k < i + 2; k++) {
      if (k < stylesList.length) {
        const s = stylesList[k];
        const title = escapeHtml(useZh ? s.titleZh : s.titleEn);
        const tagline = escapeHtml(useZh ? s.taglineZh : s.taglineEn);
        html += `    <td width="50%" valign="top">\n`;
        if (s.hasCard) {
          html += `      <a href="${galleryUrl}"><img src="${PAGES_ASSET_BASE}/cards/${s.id}.webp" width="100%" alt="${title}" /></a><br/>\n`;
        } else {
          const demo = escapeHtml(useZh ? s.demoTitleZh : s.demoTitleEn);
          html += `      <a href="${PAGES_ASSET_BASE}/demos/${s.id}/index.html">▶ ${demo}</a><br/>\n`;
        }
        html += `      <a href="styles/${s.id}/STYLE.md"><b>${title}</b></a> <sub><code>${s.id}</code></sub><br/>\n`;
        html += `      <sub>${tagline}</sub>`;
        if (s.benchmarkChannel) {
          const { url, handle, subscribersDisplay } = s.benchmarkChannel;
          const link = `<a href="${escapeHtml(url)}">${escapeHtml(handle)}</a>`;
          const subs = subscribersDisplay && escapeHtml(subscribersDisplay);
          const credit = useZh
            ? `视觉对标 ${link}${subs ? `（${subs} 订阅）` : ""}`
            : `Inspired by ${link}${subs ? ` (${subs})` : ""}`;
          html += `<br/>\n      <sub>${credit}</sub>`;
        }
        html += "\n";
        html += `    </td>\n`;
      } else {
        html += `    <td width="50%"></td>\n`;
      }
    }
    html += `  </tr>\n`;
  }
  html += `</table>\n\n`;
  return html;
}

const README_TOP12_IDS = [
  "desktop-stickman-studio",
  "kurzgesagt-cosmos",
  "teded-editorial-cutout",
  "vox-halftone",
  "llm-transformer-3d",
  "geopolitics-chokepoint",
  "lemmino-noir-dossier",
  "fern-3d-crime-room",
  "machine-cutaway-3d",
  "3d-globe-network",
  "branch-hardware-3d",
  "wealth-scale-skyscraper",
];

function buildLocaleReadme(locale, styles, stations) {
  const pack = README_PACKS[locale] || README_PACKS.en;
  const sitePack = SITE_PACKS[locale] || SITE_PACKS.en;
  const useZhAssets = locale === "zh-CN";
  const assetLang = useZhAssets ? "zh" : "en";
  const galleryUrl = locale === "en" ? `${PAGES_ASSET_BASE}/` : `${PAGES_ASSET_BASE}/?lang=${locale}`;

  const byId = new Map(styles.map((s) => [s.id, s]));
  const featured = README_TOP12_IDS.map((id) => byId.get(id)).filter(Boolean);

  const featuredBlock =
    featured.length > 0
      ? `${pack.featuredHeading}\n\n${pack.featuredQuote}\n\n` + buildStyleGrid(featured, locale, galleryUrl) + `---\n\n`
      : "";

  const stationJumpLinks = stations
    .map((st, idx) => {
      const label = (sitePack.stations && sitePack.stations[st.id]) || (useZhAssets ? st.titleZh : st.titleEn);
      return `**${String(idx + 1).padStart(2, "0")}** [${label}](#${st.id})`;
    })
    .join(" · ");

  let stationBlocks = "";
  for (let i = 0; i < stations.length; i++) {
    const st = stations[i];
    const num = String(i + 1).padStart(2, "0");
    const label = (sitePack.stations && sitePack.stations[st.id]) || (useZhAssets ? st.titleZh : st.titleEn);
    const headingText = useZhAssets ? `${st.titleZh}（${st.titleEn}）` : label;
    const handles = st.styles
      .filter((s) => s.benchmarkChannel?.handle)
      .sort((a, b) => (b.benchmarkChannel.subscribers || 0) - (a.benchmarkChannel.subscribers || 0))
      .slice(0, 4)
      .map((s) => escapeHtml(s.benchmarkChannel.handle));
    const handlesNote = handles.length ? ` · ${handles.join(", ")}` : "";
    const banner = st.styles.every((s) => s.hasCard)
      ? buildThemedPicture(
          `${PAGES_ASSET_BASE}/readme/stations/${st.id}-${assetLang}-dark.webp`,
          `${PAGES_ASSET_BASE}/readme/stations/${st.id}-${assetLang}-light.webp`,
          `${num} · ${label}`
        )
      : `<img src="${PAGES_ASSET_BASE}/logo.svg" width="18" alt="" /> ${st.styles.length} ${sitePack.countSuffix} · ${pack.nav[0]}`;

    stationBlocks += `<a id="${st.id}"></a>\n<details>\n`;
    stationBlocks += `<summary><b>${num} · ${escapeHtml(headingText)}</b> <sub>(${st.styles.length} ${escapeHtml(sitePack.countSuffix)}${handlesNote} — ${escapeHtml(pack.expandDrawerHint)})</sub></summary>\n\n<br/>\n\n`;
    stationBlocks += `<p align="center">\n  <a href="${galleryUrl}#${st.id}">\n  ${banner}\n  </a>\n</p>\n\n`;
    stationBlocks += buildStyleGrid(st.styles, locale, galleryUrl);
    stationBlocks += `</details>\n\n`;
  }

  const faqBlocks = pack.faqs
    .map(([q, a], idx) => `<details${idx < 2 ? " open" : ""}>\n<summary><b>${q}</b></summary>\n\n${a}\n\n</details>`)
    .join("\n\n");

  const badgesBar = `<p align="center">
  <a href="https://github.com/kaomei/explainer-video/stargazers"><img src="https://img.shields.io/github/stars/kaomei/explainer-video?style=flat-square&logo=github&color=18181b" alt="GitHub Stars" /></a>
  <a href="#styles"><img src="https://img.shields.io/badge/YouTube_Styles-100%2B-ef4444?style=flat-square&logo=youtube&logoColor=white" alt="100+ YouTube Styles" /></a>
  <a href="${galleryUrl}"><img src="https://img.shields.io/badge/Templates-132_Pure_Code-2563eb?style=flat-square" alt="132 Pure-Code Templates" /></a>
  <img src="https://img.shields.io/badge/AI_Video_API-%240-16a34a?style=flat-square" alt="$0 AI Video API Cost" />
  <a href="#quick-start"><img src="https://img.shields.io/badge/Agents-Claude_Code_%C2%B7_Codex_%C2%B7_Antigravity_%C2%B7_Cursor-0f172a?style=flat-square" alt="Supported Agents" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=flat-square" alt="MIT License" /></a>
</p>`;

  return `<div align="center">

<sub>${buildLangBar(locale)}</sub>

# Explainer Video

**${pack.studioLead}**

${badgesBar}

${pack.workflowLine}

<br/>

${pack.studioSub}

[**${pack.nav[0]}**](${galleryUrl}) · [${pack.nav[1]}](#quick-start) · [${pack.nav[2]}](#styles) · [${pack.nav[3]}](#faq) · [${pack.nav[5]}](#community) · [MIT](LICENSE)

<br/>

<a href="${galleryUrl}">
  <img src="${PAGES_ASSET_BASE}/readme/trailer-hero.webp" width="100%" alt="Explainer Video — Official Launch Trailer" />
</a>
<br/>
<sub><a href="${galleryUrl}"><b>▶ ${pack.watchWithSound}</b></a></sub>

</div>

---

${pack.whyHeading}

${pack.whyTable}

---

${featuredBlock}<a id="quick-start"></a>

${pack.quickHeading}

${pack.quickIntro}

${pack.step1Title}

${pack.step1Desc}

\`\`\`text
${pack.installPrompt}
\`\`\`

${pack.step2Title}

\`\`\`text
${pack.createPrompt}
\`\`\`

${pack.step3Title}

${pack.step3Desc}

\`\`\`bash
# Any GitHub repo -> 1080p Three.js Titanium MacBook launch video
npx github:kaomei/explainer-video vercel/ai

# Skyline or CLI aesthetic + both 16:9 & 9:16 + neural voiceover
npx github:kaomei/explainer-video anthropics/claude-code --style skyline --aspect both --voice

# Or render your current local project directory
npx github:kaomei/explainer-video .
\`\`\`

<details>
<summary><b>${pack.manualDetailsSummary}</b></summary>

\`\`\`bash
git clone https://github.com/kaomei/explainer-video.git
cd explainer-video
npm install

# Google Antigravity (loads Skill + Explainer Studio side-pane + director agent)
agy plugin install .

# Claude Code
ln -s "$PWD/skills/explainer-video" ~/.claude/skills/explainer-video

# OpenAI Codex / Cursor
ln -s "$PWD/skills/explainer-video" ~/.codex/skills/explainer-video
\`\`\`

</details>

---

<a id="styles"></a>

${pack.catalogHeading}

${pack.catalogIntro}

${stationJumpLinks}

<br/>

${stationBlocks}---

<a id="faq"></a>

${pack.faqHeading}

${faqBlocks}

---

<a id="community"></a>

${pack.communityHeading}

${pack.sisterText}

${pack.communityLinks}

${pack.licenseHeading}

${pack.licenseText}
`;
}

export function buildReadmes() {
  const styles = loadAllStyles().map((s) => ({
    ...s,
    hasCard: fs.existsSync(path.join(REPO_ROOT, "assets/readme/cards", `${s.id}.webp`)),
  }));
  const stations = groupByStation(styles);

  const written = [];
  for (const loc of LOCALES) {
    const content = buildLocaleReadme(loc.code, styles, stations);
    const outName = `README.${loc.code}.md`;
    fs.writeFileSync(path.join(REPO_ROOT, outName), content, "utf-8");
    written.push(outName);
    if (loc.code === "en") {
      fs.writeFileSync(path.join(REPO_ROOT, "README.md"), content, "utf-8");
      written.unshift("README.md");
    }
  }
  console.log(`Generated ${written.length} localized READMEs (${written.join(", ")}) for ${styles.length} styles.`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  buildReadmes();
}
