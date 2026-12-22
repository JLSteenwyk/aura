# Public site

[The website](https://jlsteenwyk.com/aura/) uses the project path on Jacob L. Steenwyk’s GitHub Pages domain. The source lives on `main`. A separate `gh-pages` branch holds only the built site. The existing `docs/` folder supports an offline reading edition whose links reach files outside that directory.

## Build and verify

Start from the repository root with Python 3.12, the WebP command `cwebp` and a fresh virtual environment. The site uses existing brand art and local fonts. Browser checks use temporary isolated contexts and a loopback server.

```sh
python -m pip install -r site/requirements.txt
python -m playwright install chromium webkit
python -B tools/build_readers.py --check
python -B tools/check_collection.py
python -B site/build.py --out dist/public
python -B site/check.py dist/public --browser chromium --browser webkit
python -m http.server 8020 --bind 127.0.0.1 --directory dist/public
```

Use a fresh destination for each build. Inspect the homepage, installation links, example artwork, filters and mobile prompt controls. To regenerate the 1200 × 630 sharing image after a design change, edit `site/preview.html` and run `python site/preview.py` before building. Review the resulting `brand/aura-preview.png`.

## Sources

- `docs/catalog.js` supplies the skill inventory, sample brief and checks. `docs/read/` supplies the generated methods. The public pages preserve the original sources and named examples.
- `site/content.py` supplies four project walkthroughs, tool links and common questions. Templates render visible HTML using local fonts and assets. On jlsteenwyk.com the public build loads the shared GA4 script. Offline copies, local previews and the three network-restricted editors stay independent of analytics.
- `site/build.py` creates the canonical URLs, structured data, sitemap and text index. It copies only reviewed paths from the kit manifest. The build version comes from the plugin manifest.
- `site/check.py` follows internal links including fragments, checks metadata, tests five viewport widths, tries all three prompt formats and opens the browser tools. It replaces the clipboard with a test object. Check the public release downloads separately.

## Release

For a new version, update the plugin and citation versions, publish the matching GitHub release with both archives and SHA256SUMS, then publish the verified output at the root of `gh-pages`. Keep Pages configured for that branch and path. Review the branch diff before pushing. There is no custom domain override. The links use the inherited domain and the `/aura/` prefix. Verify the live sitemap, archive checksums and new prompts after publication.
