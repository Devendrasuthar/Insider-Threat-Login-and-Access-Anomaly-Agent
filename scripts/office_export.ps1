# Update the Word table of contents and export the report and slides to PDF (needs Microsoft Office).
# Usage: powershell -File scripts/office_export.ps1
$root = Split-Path -Parent $PSScriptRoot
$deliv = Join-Path $root "deliverables"

$docx = Join-Path $deliv "Group8B_Project_Report.docx"
if (Test-Path $docx) {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $doc = $word.Documents.Open($docx)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Fields.Update() | Out-Null
    $doc.Save()
    $doc.SaveAs([ref](Join-Path $deliv "Group8B_Project_Report.pdf"), [ref]17)  # 17 = PDF
    $doc.Close()
    $word.Quit()
    "exported report PDF"
}

$pptx = Join-Path $deliv "Group8B_Presentation.pptx"
if (Test-Path $pptx) {
    $ppt = New-Object -ComObject PowerPoint.Application
    $pres = $ppt.Presentations.Open($pptx, $true, $false, $false)
    $pres.SaveAs((Join-Path $deliv "Group8B_Presentation.pdf"), 32)  # 32 = PDF
    $pres.Close()
    $ppt.Quit()
    "exported slides PDF"
}
