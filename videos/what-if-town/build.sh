for v in balloon swing brakes steps treadmill; do npx esbuild src/$v.js --bundle --format=esm --outfile=bundle-$v.js --log-level=warning; done
