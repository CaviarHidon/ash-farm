// Rebuild with "node unpack_buildings.mjs <output directory>" from a scratch
// directory containing this file and the packages below. No npm deps at runtime.
// npm install --ignore-scripts @gltf-transform/core@4.5.1 @gltf-transform/extensions@4.5.1 @gltf-transform/functions@4.5.1 meshoptimizer@1.3.0 three@0.187.0 sharp@0.35.6
// Model pages: https://tevy.dev/models/<slug>. All seven models are CC0 1.0.
import { NodeIO, getBounds } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dequantize, transformMesh } from '@gltf-transform/functions'
import { MeshoptDecoder } from 'meshoptimizer'
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import sharp from 'sharp'

const sources = [
  ['Ruin','ruined-apartment-shell',2,'85246c36f26f7a03692e15d30afab5d8a6db601c8b82c49731eb81f8e4b398f6'],
  ['Fuel','abandoned-fuel-station',2,'db23cb612ee4021742ce0cb98419dd2c6ee74a25a0d666af9c2a48da9fef228e'],
  ['Shack','scrap-shanty',1,'be31326d86981fc7b0297122179dea28efea19c442ac4910981209e3db72d95a'],
  ['Shop','corner-shop-block',2,'75fa8c125d40ef7d6a0bbe29ae76683025f02213518af9a006486c34e52bae7f'],
  ['Flat','apartment-block',2,'cff5187f528375175410f81a3ca0a24c66f7aba1a03dff066c75fdb554f5f2b1'],
  ['Tower','roof-water-tower',2,'3b7bb8f240b1f5dc9879f149cd97c68b1574b3f7a53e0fbbc19141ef729ef909'],
  ['Tenant','mixed-tenant-block',1,'9bfc1e3bd512257f33772d0b5dea850c350291873c0f860a1f6904c730c5eb69'],
]
const out = process.argv[2]
if (!out) throw Error('Pass the absolute path to Saved/StreetDress/Models')
mkdirSync(out, {recursive:true})
const lib = 'node_modules/three/examples/jsm/libs/basis/basis_transcoder'
copyFileSync(lib+'.js', 'transcoder.cjs')
const basis = await (await import('./transcoder.cjs')).default({wasmBinary:readFileSync(lib+'.wasm')})
basis.initializeBasis()
await MeshoptDecoder.ready
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder})

async function decodeImage(tex) {
  const k = new basis.KTX2File(tex.getImage())
  try {
    if (!k.isValid() || !k.startTranscoding()) throw Error('Invalid KTX2 image')
    const raw = {width:k.getWidth(), height:k.getHeight(), channels:4}
    const rgba32 = 13
    const image = new Uint8Array(k.getImageTranscodedSizeInBytes(0,0,0,rgba32))
    if (!k.transcodeImage(image,0,0,0,rgba32,0,-1,-1)) throw Error('KTX2 decoding failed')
    tex.setImage(await sharp(image,{raw}).png().toBuffer()).setMimeType('image/png')
  } finally {
    k.close()
    k.delete()
  }
}

for (const [key,slug,version,hash] of sources) {
  const name = 'TradeBlock'+key
  const input = slug+'.glb'
  const url = 'https://tevy.dev/models/'+slug+'/v'+version+'/lod0.glb'
  if (!existsSync(input)) execFileSync('curl',['-fsSL','--retry','2','-o',input,url])
  if (createHash('sha256').update(readFileSync(input)).digest('hex') !== hash) throw Error('Check download '+url)
  const doc = await io.read(input)
  await doc.transform(dequantize())
  const root = doc.getRoot()
  const scene = root.listScenes()[0]
  const before = getBounds(scene)
  for (const tex of root.listTextures()) {
    if (tex.getMimeType()==='image/ktx2') await decodeImage(tex)
  }
  // Blackout district. Lamp faces and unpowered windows reflect daylight.
  for (const mat of root.listMaterials()) {
    mat.setName(name+'_'+mat.getName()).setEmissiveFactor([0,0,0]).setEmissiveTexture(null)
  }
  for (const ext of root.listExtensionsUsed()) ext.dispose()
  // Bake the entire node hierarchy, including the closed shack door, in metres.
  // Standard glTF +Y up, +Z front becomes Blender +Z up, -Y front.
  const nodes = root.listNodes()
  const mesh = doc.createMesh(name)
  for (const node of nodes) {
    const part = node.getMesh()
    if (!part) continue
    transformMesh(part,node.getWorldMatrix())
    for (const prim of part.listPrimitives()) mesh.addPrimitive(prim)
  }
  for (const n of nodes) n.dispose()
  for (const m of root.listMeshes()) if (m!==mesh) m.dispose()
  scene.addChild(doc.createNode(name).setMesh(mesh))
  const path = join(out,name+'.glb')
  await io.write(path,doc)
  const check = await io.read(path)
  const after = getBounds(check.getRoot().listScenes()[0])
  for (const side of ['min','max']) {
    if (after[side].some((v,i)=>Math.abs(v-before[side][i])>0.0001)) throw Error('Bounds changed for '+slug)
  }
  console.log(name,mesh.listPrimitives().reduce((n,p)=>n+p.getIndices().getCount()/3,0),'triangles')
}
