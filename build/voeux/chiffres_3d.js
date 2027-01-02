// node chiffres_3d.js <dossier de three/build/three.module.js> <sortie.png> : « 2027 » doré en 3D sur fond transparent (tracés : Poppins Black)
const { chromium } = require('playwright'), fs = require('fs'), { execFileSync } = require('child_process'), [, , T, out] = process.argv;
const G = JSON.parse(execFileSync('python3', ['-c', `
import json,sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
f=TTFont(sys.argv[1]);g=f.getGlyphSet();c=f.getBestCmap();x=0;o=[]
for ch in '2027':
    p=RecordingPen();g[c[ord(ch)]].draw(p);o.append([x,[[a,[list(q) for q in b]] for a,b in p.value]]);x+=g[c[ord(ch)]].width
print(json.dumps(dict(g=o,w=x,u=f['head'].unitsPerEm)))`, __dirname + '/../node_modules/@fontsource/poppins/files/poppins-latin-900-normal.woff'], { encoding: 'utf8' }));
(async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 2400, height: 1100 } }); p.on('pageerror', e => console.log(e.message)); p.on('console', m => m.type() === 'error' && console.log(m.text()));
  await p.route('http://v/**', r => { const u = new URL(r.request().url()).pathname; u === '/' ? r.fulfill({ contentType: 'text/html', body: '<body style="margin:0;background:transparent"></body>' }) : r.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(T + u, 'utf8') }); });
  await p.goto('http://v/'); const d = await p.evaluate(async G => { const H = await import('/three.module.js'), R = new H.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }); R.setSize(2400, 1100); R.toneMapping = H.ACESFilmicToneMapping; R.toneMappingExposure = 1.0; document.body.append(R.domElement);
    // studio : boîtes lumineuses chaudes et froides, pour les reflets de l'or
    const E = new H.Scene(), bx = (c, i, w, h, x, y, z) => { const m = new H.Mesh(new H.PlaneGeometry(w, h), new H.MeshBasicMaterial({ color: new H.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); E.add(m); }; E.background = new H.Color('#4a300c');
    bx('#fff3d2', 9, 14, 3, 0, 9, 5); bx('#ffe2a0', 5, 4, 9, -10, 1, 5); bx('#ffd27a', 4, 3, 9, 10, 2, 4); bx('#5e8fe0', 2.2, 16, 3, 0, -8, 5); bx('#fff', 3, 9, 1, 2, 3, 11); bx('#ffcf70', .62, 26, 7, -3, 1.5, 12); bx('#a8701c', .6, 26, 5, 0, -5, 11); bx('#ffe9b8', 2.4, 2, 12, -6, 2, 10); bx('#e8a93a', 1.6, 8, 10, 12, 0, -3);
    const S = new H.Scene(); S.environment = new H.PMREMGenerator(R).fromScene(E, .025).texture; const M = new H.MeshStandardMaterial({ color: '#f6bd3c', metalness: 1, roughness: .2 }), M2 = new H.MeshStandardMaterial({ color: '#e0a02a', metalness: 1, roughness: .34 }), g = new H.Group(), k = 1 / G.u;
    for (const [x, ops] of G.g) { const sp = new H.ShapePath(); let c = [0, 0], s0; for (const [o, a] of ops) { if (o === 'moveTo') { sp.moveTo(...a[0]); c = s0 = a[0]; } else if (o === 'lineTo') { sp.lineTo(...a[0]); c = a[0]; } else if (o === 'qCurveTo') { for (let i = 0; i < a.length - 1; i++) { const q = a[i], e = i === a.length - 2 ? a[i + 1] : [(q[0] + a[i + 1][0]) / 2, (q[1] + a[i + 1][1]) / 2]; sp.quadraticCurveTo(...q, ...e); c = e; } } else if (o === 'curveTo') { sp.bezierCurveTo(...a[0], ...a[1], ...a[2]); c = a[2]; } else sp.lineTo(...s0); }
      const pts = sp.subPaths.map(z => z.getPoints(28)).sort((a, b) => Math.abs(H.ShapeUtils.area(b)) - Math.abs(H.ShapeUtils.area(a))), sh = new H.Shape(pts[0]); pts.slice(1).forEach(h => sh.holes.push(new H.Path(h))); const ge = new H.ExtrudeGeometry(sh, { depth: 250, bevelEnabled: true, bevelThickness: 20, bevelSize: 15, bevelSegments: 8, curveSegments: 28 }); const m = new H.Mesh(ge, [M, M2]); m.scale.setScalar(k); m.position.set((x - G.w / 2) * k, -.35, 0); g.add(m); }
    g.rotation.set(-.1, -.2, 0); S.add(g); const l = new H.DirectionalLight('#fff0c8', 2.2); l.position.set(-3, 5, 6); S.add(l); const C = new H.PerspectiveCamera(24, 2400 / 1100, .1, 50); C.position.set(0, -.12, 3.75); C.lookAt(0, -.02, 0); R.render(S, C); return R.domElement.toDataURL('image/png'); }, G);
  fs.writeFileSync(out, Buffer.from(d.split(',')[1], 'base64')); await b.close(); })();
