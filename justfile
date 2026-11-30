# Stage the website into _site, with the logo, icons and fonts it shares with the
# app, and the newest release's downloads (needs `gh`)
website-build:
    rm -rf _site
    mkdir -p _site/fonts _site/icons
    cp -r website/. _site/
    rm -f _site/README.md
    cp logo.svg _site/
    cp lib/icons/assets/*.svg _site/icons/
    cp apps/desktop/assets/fonts/NunitoSans-Medium.ttf \
       apps/desktop/assets/fonts/NunitoSans-Bold.ttf \
       apps/desktop/assets/fonts/NunitoSans-SemiExpandedBlack.ttf \
       apps/desktop/assets/fonts/OFL.txt \
       _site/fonts/
    python3 scripts/website-release.py _site/index.html

# Stage the website and serve it on localhost
website-serve port="8000": website-build
    python3 -m http.server {{ port }} --bind 127.0.0.1 --directory _site
