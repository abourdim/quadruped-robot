# Pack the viewer STLs (robot_3d/cad/<robot>/*.stl) into one JSON per robot:
# indexed Float32 positions + Uint32 indices, base64. Run after make_robots.py.
import struct, json, base64, os, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'robot_3d', 'cad')
for robot in ('quad',):
    d = os.path.join(root, robot); out = {}
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.stl'): continue
        b = open(os.path.join(d, fn), 'rb').read()
        n = struct.unpack_from('<I', b, 80)[0]
        idx, verts, keys = [], [], {}
        for i in range(n):
            o = 84 + i * 50 + 12
            for k in range(3):
                v = struct.unpack_from('<3f', b, o + 12 * k)
                key = (round(v[0], 3), round(v[1], 3), round(v[2], 3))
                if key not in keys:
                    keys[key] = len(verts); verts.append(key)
                idx.append(keys[key])
        out[fn[:-4]] = dict(p=base64.b64encode(struct.pack('<%df' % (3 * len(verts)), *[c for v in verts for c in v])).decode(),
                           i=base64.b64encode(struct.pack('<%dI' % len(idx), *idx)).decode())
    path = os.path.join(root, robot + '_meshes.json')
    json.dump(out, open(path, 'w'), separators=(',', ':'))
    print(robot, len(out), 'parts', os.path.getsize(path) // 1024, 'KB')

# Also write cad/viewer_data.js: the same data as a plain script, so index.html
# works when opened straight from disk (browsers block fetch() and WebGL image
# textures on file:// pages, but allow <script src> and data: URLs).
web = os.path.dirname(root)
data = dict(robots=json.load(open(os.path.join(root, 'robots.json'))),
            meshes={r: json.load(open(os.path.join(root, r + '_meshes.json'))) for r in ('quad',)},
            tex={})
for fn in ('quad_board.jpg',):
    data['tex'][fn] = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(web, fn), 'rb').read()).decode()
path = os.path.join(root, 'viewer_data.js')
with open(path, 'w') as f:
    f.write('window.ROBOT_DATA=' + json.dumps(data, separators=(',', ':')) + ';\n')
print('viewer_data.js', os.path.getsize(path) // 1024, 'KB')
