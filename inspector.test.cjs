const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const html = fs.readFileSync("FrameManifest.html", "utf8");
const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)];
const context = vm.createContext({});
for (const [, code] of scripts) new vm.Script(code);
vm.runInContext(scripts[0][1], context);
const {inspect, suggest} = context;
const names = ["a_0001.png", "a_0004.png", "b_0999.png"];
const options = suggest(names);
test("infer prefix, width and bounds from matching files", () => {
  assert.deepEqual({...options}, {prefix:"a_",digits:4,first:1,last:4,fps:24});
});
test("group missing ranges and count unrelated files", () => {
  const r = inspect(names, options);
  assert.equal(r.ignored, 1);
  assert.equal(r.gaps.length, 1);
  assert.deepEqual([...r.missing], ["a_0002.png", "a_0003.png"]);
});
test("include planned edges and keep shot positions one-based", () => {
  const r = inspect(names, {...options,first:0,last:5});
  assert.equal(r.gaps.length, 3);
  assert.equal(r.manifest.shots[0].start,1);
  assert.equal(r.manifest.shots[0].end,6);
  assert.equal(r.manifest.assets.render.files[0],"a_0000.png");
});
test("reject unsafe paths, fractional rates and impossible ranges", () => {
  for(const change of [{prefix:"../"},{first:-1},{last:0},{digits:0},{fps:1.2},
                       {digits:6,last:100001},{last:10000}])
    assert.throws(()=>inspect(names,{...options,...change}));
});
test("ignore different extensions and padding", () => {
  assert.throws(()=>suggest(["scene.png","a_0001.jpg"]));
  assert.equal(inspect(["a_1.png","a_0002.PNG"],options).missing.length,4);
});
test("exactly 100000 frames stay within 60 strip segments", () => {
  const r=inspect([],{...options,first:0,last:99999,digits:5});
  assert.equal(r.gaps.length,1);
  assert.ok(r.bins.length<=60);
});
test("manifest works end to end with the Python validator", () => {
  const os = require("node:os"), path = require("node:path");
  const {spawnSync} = require("node:child_process");
  const root = fs.mkdtempSync(path.join(os.tmpdir(),"frame-check-"));
  try {
    const demo = spawnSync("python",[path.resolve("demo.py")],{cwd:root});
    assert.equal(demo.status,0,String(demo.stderr));
    const folder = path.join(root,"sample");
    const files = fs.readdirSync(folder).filter(f=>f.endsWith(".png"));
    const file = path.join(folder,"generated.json");
    for(const last of [4,5]){
      const r=inspect(files,{...suggest(files),last});
      fs.writeFileSync(file,JSON.stringify(r.manifest));
      const check=spawnSync("python",["framemanifest.py",file,"--json"]);
      assert.equal(check.status,last===4?0:1,String(check.stderr));
      assert.equal(JSON.parse(check.stdout).ok,last===4);
    }
  } finally {
    fs.rmSync(root,{recursive:true,force:true});
  }
});
