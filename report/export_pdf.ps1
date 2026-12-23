param(
    [string]$DocxPath = "d:\PTTK\Bao_cao_Do_an_PTTK_HTTT_De_tai_27_KMA_NetInfra.docx",
    [string]$PdfPath  = "d:\PTTK\Bao_cao_Do_an_PTTK_HTTT_De_tai_27_KMA_NetInfra.pdf"
)

$ErrorActionPreference = "Stop"

$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0

    $doc = $word.Documents.Open($DocxPath)

    # Chuẩn hóa style TOC tích hợp của Word (không phụ thuộc ngôn ngữ Windows/Office)
    # wdStyleTOC1=-20 (đậm cho tên Chương), wdStyleTOC2=-21, wdStyleTOC3=-22, wdStyleTOC4=-23 (Danh mục Hình/Bảng)
    $tocStyles = @(
        @{ id = -20; size = 12.5; bold = $true;  indentCm = 0.0; sb = 3.0; sa = 1.5; ls = 1.15 },
        @{ id = -21; size = 12.0; bold = $false; indentCm = 0.6; sb = 0.0; sa = 1.0; ls = 1.15 },
        @{ id = -22; size = 12.0; bold = $false; indentCm = 1.2; sb = 0.0; sa = 1.0; ls = 1.15 },
        @{ id = -23; size = 12.0; bold = $false; indentCm = 0.0; sb = 0.0; sa = 1.0; ls = 1.10 }
    )
    foreach ($ts in $tocStyles) {
        $st = $doc.Styles.Item($ts.id)
        $st.Font.Name = "Times New Roman"
        $st.Font.Size = $ts.size
        $st.Font.Bold = [int]$ts.bold
        $st.Font.Italic = 0
        $st.Font.Color = 0
        $st.ParagraphFormat.FirstLineIndent = 0
        $st.ParagraphFormat.LeftIndent = $word.CentimetersToPoints($ts.indentCm)
        $st.ParagraphFormat.SpaceBefore = $ts.sb
        $st.ParagraphFormat.SpaceAfter = $ts.sa
        $st.ParagraphFormat.LineSpacingRule = 5 # wdLineSpaceMultiple
        $st.ParagraphFormat.LineSpacing = $word.LinesToPoints($ts.ls)
    }

    $doc.Repaginate()

    # Pass 1: Update all TOC / List of Figures / List of Tables and fields
    $tocCount = $doc.TablesOfContents.Count
    Write-Host "Found TablesOfContents: $tocCount"
    for ($i = 1; $i -le $tocCount; $i++) {
        $doc.TablesOfContents.Item($i).Update()
    }
    $doc.Fields.Update() | Out-Null

    # Update header/footer fields in all sections
    foreach ($sec in $doc.Sections) {
        foreach ($hdr in $sec.Headers) {
            if ($hdr.Range.Fields.Count -gt 0) { $hdr.Range.Fields.Update() | Out-Null }
        }
        foreach ($ftr in $sec.Footers) {
            if ($ftr.Range.Fields.Count -gt 0) { $ftr.Range.Fields.Update() | Out-Null }
        }
    }

    # Pass 2: Repaginate and update TOCs again so page numbers reflect final TOC lengths
    $doc.Repaginate()
    for ($i = 1; $i -le $tocCount; $i++) {
        $doc.TablesOfContents.Item($i).Update()
    }
    $doc.Repaginate()

    $doc.Save()
    $doc.ExportAsFixedFormat($PdfPath, 17)
    Write-Host "EXPORTED PDF: $PdfPath ($((Get-Item $PdfPath).Length) bytes, Pages=$($doc.ComputeStatistics(2)))"
}
finally {
    if ($doc -ne $null) {
        $doc.Close($false)
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) | Out-Null
    }
    if ($word -ne $null) {
        $word.Quit()
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
