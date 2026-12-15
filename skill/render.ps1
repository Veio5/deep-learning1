$ErrorActionPreference='Stop'
$dir=(Resolve-Path "$PSScriptRoot/../report").Path
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try {
 $doc=$word.Documents.Open("$dir\final.docx",$false,$true)
 $doc.Repaginate()
 $doc.ComputeStatistics(2)
 $doc.ExportAsFixedFormat("$dir\final.pdf",17)
 $doc.Close([ref]0)
} finally {$word.Quit([ref]0)}
