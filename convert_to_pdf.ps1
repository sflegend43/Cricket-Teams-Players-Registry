$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $docPath = (Resolve-Path "report_output\Cricket_Registry_SRS_Template.docx").Path
    $pdfPath = [System.IO.Path]::Combine((Resolve-Path "report_output").Path, "Cricket_Registry_SRS_Template_preview.pdf")
    Write-Host "Opening $docPath..."
    $doc = $word.Documents.Open($docPath)
    Write-Host "Updating document fields..."
    $doc.Fields.Update()
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    foreach ($tof in $doc.TablesOfFigures) {
        $tof.Update()
    }
    $pageCount = $doc.ComputeStatistics([Microsoft.Office.Interop.Word.WdStatistic]::wdStatisticPages)
    Write-Host "Total Document Page Count: $pageCount"
    $doc.Save()
    Write-Host "Exporting to PDF: $pdfPath..."
    $doc.ExportAsFixedFormat($pdfPath, 17) # 17 = wdExportFormatPDF
    Write-Host "PDF exported successfully!"
}
finally {
    if ($doc) { $doc.Close([ref]$false) }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
