param([string]$Root='D:\RoadVoice')
$ErrorActionPreference='Stop'
$source=Join-Path $Root 'Data\Raw\netherlands-261205.osm.pbf'
$expected=1415215115
if(!(Test-Path -LiteralPath $source) -or (Get-Item -LiteralPath $source).Length -ne $expected){throw 'The complete pinned Netherlands PBF is required.'}
$ram=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory*1KB
if($ram -lt 6GB){throw 'At least 6 GiB free RAM required. Stop the emulator before starting the map build.'}
if((Get-PSDrive D).Free -lt 30GB){throw 'At least 30 GiB free disk space required.'}
$jar=Join-Path $Root 'Tools\planetiler.jar'
if((Get-FileHash $jar -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'ab583af53394d7e0218b8af209e9beb94138e64089f4cac5d087aac8b56e2d81'){throw 'Planetiler version or checksum mismatch'}
$java='C:\Program Files\Android\Android Studio\jbr\bin\java.exe'
$work=Join-Path $Root 'Data\Planetiler'
New-Item -ItemType Directory -Force $work|Out-Null
$out=Join-Path $Root 'Data\Packages\netherlands-261205.pmtiles'
if(Test-Path -LiteralPath $out){throw 'Existing map will not be overwritten.'}
$staging=Join-Path $work 'netherlands-staging.pmtiles'
if(Test-Path -LiteralPath $staging){throw 'Existing staging map must be inspected before retry.'}
Push-Location $work
try{
  & $java -Xmx4g -jar $jar --download --area=netherlands "--osm-path=$source" "--output=$staging" --threads=2 --nodemap-storage=mmap --storage=mmap
  if($LASTEXITCODE -ne 0){throw "Planetiler exit: $LASTEXITCODE"}
  $f=[IO.File]::OpenRead($staging)
  try{$b=New-Object byte[] 8; if($f.Read($b,0,8) -ne 8 -or [Text.Encoding]::ASCII.GetString($b,0,7) -ne 'PMTiles' -or $b[7] -ne 3){throw 'PMTiles v3 header invalid'}}finally{$f.Dispose()}
  Move-Item -LiteralPath $staging -Destination $out
  [ordered]@{status='test_only';source='netherlands-261205.osm.pbf';bytes=(Get-Item $out).Length;sha256=(Get-FileHash $out -Algorithm SHA256).Hash.ToLowerInvariant()}|ConvertTo-Json|Set-Content "$out.json" -Encoding UTF8
  Get-Item $out|Format-List FullName,Length
}finally{Pop-Location}