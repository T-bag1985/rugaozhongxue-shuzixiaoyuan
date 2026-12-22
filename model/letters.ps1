# Rebuild optional glyph outlines for the field only, using Windows fonts.
Add-Type -AssemblyName System.Drawing
$font = [System.Drawing.FontFamily]::new('Microsoft YaHei')
$data = [ordered]@{}
foreach ($c in '每天锻炼一小时健康工作五十年幸福生活一辈子'.ToCharArray()) {
 $p = [System.Drawing.Drawing2D.GraphicsPath]::new()
 $p.AddString([string]$c,$font,1,1024,[System.Drawing.PointF]::Empty,[System.Drawing.StringFormat]::GenericTypographic)
 $p.Flatten($null,1.4)
 $points = $p.PathPoints
 $types = $p.PathTypes
 $lines = @()
 for ($i = 0; $i -lt $points.Length; $i++) {
  $lines += ,@([math]::Round($points[$i].X,2),[math]::Round($points[$i].Y,2),[int]$types[$i])
 }
 $data[[string]$c]=$lines
 $p.Dispose()
}
$data | ConvertTo-Json -Compress -Depth 6 | Set-Content -Encoding utf8 -LiteralPath glyphs.json
python glyphs.py
