// playwright を chokotto/node_modules か、環境に入っているものから読む
module.exports = (() => {
  try { return require('playwright'); } catch (e) {
    const { execSync } = require('child_process');
    return require(execSync('npm root -g').toString().trim() + '/playwright');
  }
})();
