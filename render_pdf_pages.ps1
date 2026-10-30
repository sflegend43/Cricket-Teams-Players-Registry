param(
    [string]$PdfPath = "report_output\Cricket_Registry_SRS_Template_preview.pdf",
    [int[]]$PageNumbers = @(12, 18, 32, 45, 46),
    [string]$OutputDir = "report_output\preview_pages"
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
}

$fullPdfPath = (Resolve-Path $PdfPath).Path

[System.Reflection.Assembly]::LoadWithPartialName('System.Runtime.WindowsRuntime') | Out-Null
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime] | Out-Null

$storageTask = [Windows.Storage.StorageFile]::GetFileFromPathAsync($fullPdfPath)
$asTaskMethod = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { 
    $_.Name -eq 'AsTask' -and 
    $_.IsGenericMethod -and 
    $_.GetParameters().Length -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -like 'IAsyncOperation*'
} | Select-Object -First 1

$storageFileTask = $asTaskMethod.MakeGenericMethod([Windows.Storage.StorageFile]).Invoke($null, @($storageTask))
$storageFile = $storageFileTask.GetAwaiter().GetResult()

$pdfDocTask = [Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($storageFile)
$pdfDocTaskResolved = $asTaskMethod.MakeGenericMethod([Windows.Data.Pdf.PdfDocument]).Invoke($null, @($pdfDocTask))
$pdfDoc = $pdfDocTaskResolved.GetAwaiter().GetResult()

Write-Host "Total PDF Pages in Document: $($pdfDoc.PageCount)"

foreach ($pgNum in $PageNumbers) {
    if ($pgNum -le $pdfDoc.PageCount) {
        $page = $pdfDoc.GetPage($pgNum - 1)
        $outImgPath = [System.IO.Path]::Combine((Resolve-Path $OutputDir).Path, "page_$pgNum.png")
        
        $outFileTask = [Windows.Storage.StorageFile]::GetFileFromPathAsync($outImgPath)
        # Create empty file first
        [System.IO.File]::WriteAllBytes($outImgPath, @())
        
        $outFileAsync = [Windows.Storage.StorageFile]::GetFileFromPathAsync($outImgPath)
        $outFile = $asTaskMethod.MakeGenericMethod([Windows.Storage.StorageFile]).Invoke($null, @($outFileAsync)).GetAwaiter().GetResult()
        
        $streamAsync = $outFile.OpenAsync([Windows.Storage.FileAccessMode]::ReadWrite)
        $stream = $asTaskMethod.MakeGenericMethod([Windows.Storage.Streams.IRandomAccessStream]).Invoke($null, @($streamAsync)).GetAwaiter().GetResult()
        
        $renderAsync = $page.RenderToStreamAsync($stream)
        $asVoidTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { 
            $_.Name -eq 'AsTask' -and 
            $_.GetParameters().Length -eq 1 -and
            $_.GetParameters()[0].ParameterType.Name -like 'IAsyncAction*'
        } | Select-Object -First 1
        
        $asVoidTask.Invoke($null, @($renderAsync)).GetAwaiter().GetResult()
        $stream.Dispose()
        Write-Host "Rendered Page $pgNum to $outImgPath"
    }
}
