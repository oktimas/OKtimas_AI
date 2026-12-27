const fs=require('fs'),z=require('zlib');const b=fs.readFileSync(process.argv[2]);fs.writeFileSync(process.argv[3], z.zstdDecompressSync(b));console.log('ok');
