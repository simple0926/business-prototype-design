#!/usr/bin/env node

import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";

const MIME_TYPES = {
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".gif": "image/gif",
  ".svg": "image/svg+xml",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
  ".woff": "font/woff",
  ".woff2": "font/woff2",
  ".ttf": "font/ttf",
  ".otf": "font/otf",
  ".eot": "application/vnd.ms-fontobject",
  ".json": "application/json",
};

function parseArgs(argv) {
  const args = {};
  for (let index = 0; index < argv.length; index += 1) {
    const key = argv[index];
    if (!key.startsWith("--")) throw new Error(`Unexpected argument: ${key}`);
    const value = argv[index + 1];
    if (!value || value.startsWith("--")) throw new Error(`Missing value for ${key}`);
    args[key.slice(2)] = value;
    index += 1;
  }
  return args;
}

function isExternalUrl(value) {
  return /^(?:https?:)?\/\//i.test(value.trim());
}

function isEmbeddedUrl(value) {
  const trimmed = value.trim();
  return !trimmed || /^(?:data:|blob:|#|javascript:)/i.test(trimmed);
}

function stripQueryAndHash(ref) {
  return ref.split(/[?#]/, 1)[0];
}

function resolveLocalAsset(baseDir, assetRoot, ref) {
  const cleanRef = stripQueryAndHash(ref.trim());
  if (cleanRef.startsWith("/")) {
    return path.resolve(assetRoot, cleanRef.replace(/^\/+/, ""));
  }
  return path.resolve(baseDir, cleanRef);
}

async function toDataUri(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  const mime = MIME_TYPES[ext] || "application/octet-stream";
  const bytes = await readFile(filePath);
  return `data:${mime};base64,${bytes.toString("base64")}`;
}

async function inlineCssUrls(css, cssDir, assetRoot) {
  const importPattern = /@import\s+(?:url\(\s*)?(['"]?)([^)'";\s]+)\1\s*\)?\s*;/gi;
  for (const match of css.matchAll(importPattern)) {
    const ref = match[2];
    if (isExternalUrl(ref)) {
      throw new Error(`External CSS @import cannot be inlined: ${ref}`);
    }
    if (!isEmbeddedUrl(ref)) {
      const importedPath = resolveLocalAsset(cssDir, assetRoot, ref);
      const importedCss = await readFile(importedPath, "utf8");
      const inlinedImport = await inlineCssUrls(importedCss, path.dirname(importedPath), assetRoot);
      css = css.replace(match[0], () => inlinedImport);
    }
  }

  const urlPattern = /url\(\s*(['"]?)([^)'"\s]+)\1\s*\)/gi;
  const matches = [...css.matchAll(urlPattern)];
  for (const match of matches) {
    const ref = match[2];
    if (isEmbeddedUrl(ref)) continue;
    if (isExternalUrl(ref)) {
      throw new Error(`External CSS URL cannot be inlined: ${ref}`);
    }
    const assetPath = resolveLocalAsset(cssDir, assetRoot, ref);
    const dataUri = await toDataUri(assetPath);
    css = css.replace(match[0], () => `url("${dataUri}")`);
  }
  return css;
}

function assertNoRelativeModuleImports(javascript, sourceLabel) {
  const relativeImportPattern =
    /(?:^|[^\w$])(?:import|export)\s+(?:[^'"]*?\s+from\s+)?['"](\.{1,2}\/[^'"]+|\/[^'"]+)['"]|import\(\s*['"](\.{1,2}\/[^'"]+|\/[^'"]+)['"]\s*\)/gm;
  const match = relativeImportPattern.exec(javascript);
  if (match) {
    const specifier = match[1] || match[2];
    throw new Error(
      `Unbundled relative ES module import (${specifier}) found in ${sourceLabel}. Bundle JS chunks into a single file (e.g. esbuild --bundle or vite-plugin-singlefile) before running build-standalone.mjs.`
    );
  }
}

const args = parseArgs(process.argv.slice(2));
if (!args.input || !args.output) {
  throw new Error("Usage: node build-standalone.mjs --input <built-index.html> --output <standalone.html>");
}

const inputPath = path.resolve(args.input);
const outputPath = path.resolve(args.output);
const assetRoot = path.dirname(inputPath);
let html = await readFile(inputPath, "utf8");

const stylesheetPattern = /<link\b(?=[^>]*\brel=["']stylesheet["'])(?=[^>]*\bhref=["']([^"']+)["'])[^>]*>/gi;
const scriptPattern = /<script\b(?=[^>]*\bsrc=["']([^"']+)["'])[^>]*>\s*<\/script>/gi;
const imgPattern = /<img\b([^>]*?)\bsrc=(["'])([^"']+)\2([^>]*)>/gi;

const stylesheetMatches = [...html.matchAll(stylesheetPattern)];
for (const match of stylesheetMatches) {
  const href = match[1];
  if (isExternalUrl(href)) throw new Error(`External stylesheet cannot be inlined: ${href}`);
  const cssPath = resolveLocalAsset(assetRoot, assetRoot, href);
  const rawCss = await readFile(cssPath, "utf8");
  const inlinedCss = await inlineCssUrls(rawCss, path.dirname(cssPath), assetRoot);
  const safeCss = inlinedCss.replace(/<\/style>/gi, "<\\/style>");
  html = html.replace(match[0], () => `<style>\n${safeCss}\n</style>`);
}

const scriptMatches = [...html.matchAll(scriptPattern)];
for (const match of scriptMatches) {
  const src = match[1];
  if (isExternalUrl(src)) throw new Error(`External script cannot be inlined: ${src}`);
  const jsPath = resolveLocalAsset(assetRoot, assetRoot, src);
  const javascript = await readFile(jsPath, "utf8");
  const isModule = /\btype=["']module["']/i.test(match[0]);
  if (isModule) {
    assertNoRelativeModuleImports(javascript, src);
  }
  const type = isModule ? ' type="module"' : "";
  const safeJs = javascript.replace(/<\/script>/gi, "<\\/script>");
  html = html.replace(match[0], () => `<script${type}>\n${safeJs}\n</script>`);
}

const imgMatches = [...html.matchAll(imgPattern)];
for (const match of imgMatches) {
  const src = match[3];
  if (isEmbeddedUrl(src)) continue;
  if (isExternalUrl(src)) throw new Error(`External image cannot be inlined: ${src}`);
  const imgPath = resolveLocalAsset(assetRoot, assetRoot, src);
  const dataUri = await toDataUri(imgPath);
  html = html.replace(match[0], () => `<img${match[1]}src="${dataUri}"${match[4]}>`);
}

if (stylesheetMatches.length === 0 || scriptMatches.length === 0) {
  throw new Error("Expected at least one generated stylesheet and script in the built HTML.");
}

await writeFile(outputPath, html, "utf8");
console.log(outputPath);
