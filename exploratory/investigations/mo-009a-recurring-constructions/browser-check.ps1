param(
  [string]$ProjectRoot = (Join-Path $PSScriptRoot '../../..'),
  [string]$ScratchRoot = (Join-Path ([System.IO.Path]::GetTempPath()) 'math-ops'),
  [string]$BrowserPath,
  [string]$PublicResultPath
)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
# Raw DOM, browser profiles and logs are private local execution evidence.
# Every invocation gets a separate directory; only the structured result is public.
$scratchRoot = Join-Path ([IO.Path]::GetFullPath($ScratchRoot)) ('browser-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $scratchRoot -Force | Out-Null
if (-not $BrowserPath) {
  foreach ($name in @('msedge','msedge.exe','chromium','chromium-browser','google-chrome','chrome')) {
    $candidate = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue
    if ($candidate) { $BrowserPath = $candidate.Source; break }
  }
  if (-not $BrowserPath) {
    foreach ($base in @(${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA)) {
      if (-not $base) { continue }
      $candidate = Join-Path $base 'Microsoft/Edge/Application/msedge.exe'
      if (Test-Path -LiteralPath $candidate -PathType Leaf) { $BrowserPath = $candidate; break }
    }
  }
}
if (-not $BrowserPath) { throw 'No browser found. Supply -BrowserPath for an installed Chromium-based browser.' }
$BrowserPath = (Resolve-Path -LiteralPath $BrowserPath).Path
$folders = @('mo-009a-recurring-constructions','mo-009b-compositional-compatibility','mo-009c-identity-under-transformation','mo-010b-cross-corpus-commutativity')
$results = @()
for ($i = 0; $i -lt 4; $i++) {
  $runName = if ($i -eq 3) {'snapshot-v2'} else {'snapshot-v3'}
  $page = Join-Path $projectRoot "exploratory/investigations/$($folders[$i])/runs/$runName/observatory.html"
  $testScript = @'
<script>
try {
let checks=0;const assert=(ok,msg)=>{if(!ok)throw Error(msg);checks++};
assert(document.querySelector('h1').textContent.length>0,'initial rendering');
if(typeof MODE !== 'undefined'){
  assert(cards && Object.keys(cards).length>0,'source cards');
  if(MODE===0){for(const f of D.families){selectFamily(f);assert(el('left').textContent.includes(f.members[0]),'family '+f.id)}
    assert(getComputedStyle(el('statusLabel')).display==='none','hidden pair filter');
    const panel=el('specialControls').querySelector('select');
    const boxes=[...el('specialControls').querySelectorAll('input[type=checkbox]')];
    for(const prefix of Object.keys(D.panels)){panel.value=prefix;for(let n=0;n<16;n++){boxes.forEach((b,k)=>b.checked=!!(n&(1<<k)));panel.onchange();assert(el('left').textContent.includes(prefix+n),'parameter '+prefix+n)}}
  }else if(MODE===1){for(const p of D.pairs){selectPair(p);assert(el('selection').textContent.includes(p.labels[0]),'pair selection')}
    el('status').value='absent';renderList();assert(el('matchCount').textContent.startsWith('80 '),'absent filter');
    el('status').value='rare';renderList();assert(el('matchCount').textContent.startsWith('418 '),'rare filter');
    el('status').value='all';renderList();
  }else{for(const p of D.comparisons){selectIdentity(p);assert(el('detail').textContent.includes('Formula tokens'),'identity criteria')}}
  el('query').value='NO_SUCH_LABEL_99999';renderList();assert(el('matchCount').textContent.startsWith('0 '),'search empty state');el('query').value='';renderList();
  evidence('left',Object.keys(cards)[0]);assert(el('criterion').textContent.startsWith('Cards show independent'),'cleared stale comparison');
}else{
  for(const c of D.candidates){el('case').value=c.id;chooseCase();assert(el('title').textContent===c.title,'candidate '+c.id);
    for(const name of c.metamath){el('mmSelect').value=name;showMM();assert(el('mmCard').textContent.includes('Mandatory disjoint-variable pairs'),'MM interface '+name)}
    for(const name of c.lean){el('leanSelect').value=name;showLean();assert(el('leanCard').textContent.includes('Recorded axiom audit'),'Lean interface '+name);
      for(const kind of ['type_refs','value_refs']){el('leanKind').value=kind;drawLean();assert(el('leanCount').textContent.startsWith(D.lean[name][kind].length+' '),'edge count')}}
  }
  el('case').value='C1';chooseCase();assert(el('sources').querySelectorAll('details').length>0,'source excerpts');
}
const result=document.createElement('pre');result.id='browser-test-result';result.textContent=JSON.stringify({passed:true,checks});document.body.prepend(result);
}catch(e){const result=document.createElement('pre');result.id='browser-test-result';result.textContent=JSON.stringify({passed:false,error:e.stack});document.body.prepend(result)}
</script>
'@
  $testPage = Join-Path $scratchRoot "math-view-test-$i.html"
  [IO.File]::WriteAllText($testPage,([IO.File]::ReadAllText($page)).Replace('</html>',"$testScript</html>"))
  $stdout = Join-Path $scratchRoot "math-view-test-$i.dom"
  $stderr = Join-Path $scratchRoot "math-view-test-$i.stderr"
  $imagePath = Join-Path $scratchRoot "math-view-test-$i.png"
  $profile = Join-Path $scratchRoot "edge-math-test-$i"
  $browserArgs = @('--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--disable-component-update',"--user-data-dir=$profile",'--dump-dom',"--screenshot=$imagePath",'--window-size=1440,1800',([Uri]$testPage).AbsoluteUri)
  # PowerShell 7 / .NET argument lists preserve spaces without shell quoting.
  $startInfo = [Diagnostics.ProcessStartInfo]::new($BrowserPath)
  $startInfo.UseShellExecute = $false
  $startInfo.CreateNoWindow = $true
  $startInfo.WindowStyle = [Diagnostics.ProcessWindowStyle]::Hidden
  $startInfo.RedirectStandardOutput = $true
  $startInfo.RedirectStandardError = $true
  foreach ($argument in $browserArgs) { $startInfo.ArgumentList.Add($argument) }
  $proc = [Diagnostics.Process]::Start($startInfo)
  $outTask = $proc.StandardOutput.ReadToEndAsync()
  $errTask = $proc.StandardError.ReadToEndAsync()
  if (-not $proc.WaitForExit(15000)) { $proc.Kill(); throw "Browser timed out for view $i" }
  if (-not $outTask.Wait(10000) -or -not $errTask.Wait(10000)) { throw "Browser output timed out for view $i" }
  $dom = $outTask.Result
  [IO.File]::WriteAllText($stdout, $dom)
  [IO.File]::WriteAllText($stderr, $errTask.Result)
  $proc.Dispose()
  $match = [regex]::Match($dom,'<pre id="browser-test-result">(.*?)</pre>')
  if (-not $match.Success) {throw "No browser result for view $i"}
  $result = [System.Net.WebUtility]::HtmlDecode($match.Groups[1].Value) | ConvertFrom-Json
  if (-not $result.passed) { throw "Browser assertion failed for view $i; details retained in private scratch." }
  $results += @{view=$folders[$i];run=$runName;result=@{passed=$true;checks=[int]$result.checks}}
}
$publicJson = $results | ConvertTo-Json -Depth 5
$publicJson | Set-Content (Join-Path $scratchRoot 'math-view-browser-results.json')
if ($PublicResultPath) {
  if (Test-Path -LiteralPath $PublicResultPath) { throw 'Public result exists; choose a new output path.' }
  $publicParent = Split-Path -Parent ([IO.Path]::GetFullPath($PublicResultPath))
  New-Item -ItemType Directory -Force -Path $publicParent | Out-Null
  $publicJson | Set-Content -LiteralPath $PublicResultPath
}
$publicJson
