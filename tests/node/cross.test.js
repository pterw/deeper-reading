import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { appendFileSync, existsSync, mkdirSync, mkdtempSync, rmSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { findPython, parseJson, runNodeCli, runPythonCli } from "./helpers.js";

function sandboxFor(t) {
  const sandbox = mkdtempSync(path.join(os.tmpdir(), "deeper-reading-cross-"));
  t.after(() => rmSync(sandbox, { recursive: true, force: true }));
  const home = path.join(sandbox, "home");
  const project = path.join(sandbox, "project");
  mkdirSync(home);
  mkdirSync(project);
  return { home, project };
}

function installArgs(project) {
  return [
    "install", "--target", "generic-agents", "--scope", "project",
    "--project-dir", project, "--document-profile", "standalone", "--json"
  ];
}

function verifyArgs(project) {
  return [
    "verify", "--target", "generic-agents", "--scope", "project",
    "--project-dir", project, "--json"
  ];
}

function uninstallArgs(project) {
  return [
    "uninstall", "--target", "generic-agents", "--scope", "project",
    "--project-dir", project, "--json"
  ];
}

function run(runner, args, { home, project }) {
  const result = runner(args, { cwd: project, home });
  return { result, body: result.stdout.trim() ? parseJson(result.stdout) : null };
}

test("an install by one installer verifies under the other", (t) => {
  const nodeBox = sandboxFor(t);
  const nodeInstall = run(runNodeCli, installArgs(nodeBox.project), nodeBox);
  assert.equal(nodeInstall.result.status, 0, nodeInstall.result.stderr);
  assert.equal(nodeInstall.body.state, "installed");
  const pythonVerify = run(runPythonCli, verifyArgs(nodeBox.project), nodeBox);
  assert.equal(pythonVerify.result.status, 0, pythonVerify.result.stdout + pythonVerify.result.stderr);
  assert.equal(pythonVerify.body.passed, true);

  const pythonBox = sandboxFor(t);
  const pythonInstall = run(runPythonCli, installArgs(pythonBox.project), pythonBox);
  assert.equal(pythonInstall.result.status, 0, pythonInstall.result.stderr);
  assert.equal(pythonInstall.body.state, "installed");
  const nodeVerify = run(runNodeCli, verifyArgs(pythonBox.project), pythonBox);
  assert.equal(nodeVerify.result.status, 0, nodeVerify.result.stdout + nodeVerify.result.stderr);
  assert.equal(nodeVerify.body.passed, true);

  assert.deepEqual(nodeInstall.body.receipt.payload_hashes, pythonInstall.body.receipt.payload_hashes);
});

test("a file corrupted after a Node install fails the Python verify", (t) => {
  const box = sandboxFor(t);
  const install = run(runNodeCli, installArgs(box.project), box);
  assert.equal(install.result.status, 0, install.result.stderr);
  const [relative] = Object.keys(install.body.receipt.payload_hashes);
  appendFileSync(path.join(install.body.target, relative), "\ncorrupted\n");
  const verify = run(runPythonCli, verifyArgs(box.project), box);
  assert.equal(verify.body.passed, false);
  assert.notEqual(verify.result.status, 0);
});

// Runs an installed script the way an agent does, with Python's bytecode writing at its default.
function runInstalledScript(target, name, { home, project }) {
  const { command, prefix } = findPython();
  const env = { ...process.env, HOME: home, USERPROFILE: home };
  delete env.PYTHONDONTWRITEBYTECODE;
  delete env.PYTHONPYCACHEPREFIX;
  return spawnSync(command, [...prefix, path.join(target, "scripts", name), "--help"], {
    cwd: project, env, encoding: "utf8", timeout: 30000
  });
}

for (const [installer, runner] of [["Node", runNodeCli], ["Python", runPythonCli]]) {
  test(`the ${installer} installer reinstalls after a script has run and an uninstall`, (t) => {
    const box = sandboxFor(t);
    const install = run(runner, installArgs(box.project), box);
    assert.equal(install.result.status, 0, install.result.stderr);
    const { target } = install.body;
    const script = runInstalledScript(target, "extract_markdown.py", box);
    assert.equal(script.status, 0, script.stderr);

    const uninstall = run(runner, uninstallArgs(box.project), box);
    assert.equal(uninstall.result.status, 0, uninstall.result.stderr);
    assert.equal(uninstall.body.preserved_root, false);
    assert.equal(existsSync(target), false);

    const reinstall = run(runner, installArgs(box.project), box);
    assert.equal(reinstall.result.status, 0, reinstall.result.stdout + reinstall.result.stderr);
  });
}
