' ============================================================
'  Mega APS — Inicializador silencioso
'  Inicia a API e o Frontend em background, sem janelas.
'  Para encerrar, rode: parar.bat
' ============================================================

Dim oShell, oFSO, sDir, sPID

Set oShell = CreateObject("WScript.Shell")
Set oFSO   = CreateObject("Scripting.FileSystemObject")

' Pasta raiz do projeto (onde este .vbs está)
sDir = oFSO.GetParentFolderName(WScript.ScriptFullName)

' ----------------------------------------------------------
' Verifica se já está rodando (checa pid.txt)
' ----------------------------------------------------------
Dim sPidFile
sPidFile = sDir & "\mega-aps.pid"

If oFSO.FileExists(sPidFile) Then
    Dim oFile, sPids
    Set oFile = oFSO.OpenTextFile(sPidFile, 1)
    sPids = oFile.ReadAll
    oFile.Close
    If Trim(sPids) <> "" Then
        MsgBox "Mega APS já parece estar rodando." & vbCrLf & _
               "PIDs registrados: " & sPids & vbCrLf & vbCrLf & _
               "Se não estiver, delete mega-aps.pid e tente novamente.", _
               vbInformation, "Mega APS"
        WScript.Quit
    End If
End If

' ----------------------------------------------------------
' 1. Garante que o build do frontend existe
' ----------------------------------------------------------
Dim sFrontDist
sFrontDist = sDir & "\frontend\dist"

If Not oFSO.FolderExists(sFrontDist) Then
    ' Precisa buildar — roda em janela minimizada (não tem como esconder npm)
    Dim oBuild
    Set oBuild = oShell.Exec("cmd /c cd /d """ & sDir & "\frontend"" && npm install --no-fund --no-audit && npm run build")
    ' Aguarda finalizar
    Do While oBuild.Status = 0
        WScript.Sleep 1000
    Loop
    If oBuild.ExitCode <> 0 Then
        MsgBox "Erro ao gerar build do frontend." & vbCrLf & _
               "Execute run-all.bat manualmente para ver os detalhes.", _
               vbCritical, "Mega APS — Erro"
        WScript.Quit 1
    End If
End If

' ----------------------------------------------------------
' 2. Cria pasta de logs antes de qualquer coisa
' ----------------------------------------------------------
If Not oFSO.FolderExists(sDir & "\logs") Then
    oFSO.CreateFolder(sDir & "\logs")
End If

' ----------------------------------------------------------
' 3. Inicia a API Python (porta 8080) — sem janela (0)
' ----------------------------------------------------------
Dim pidAPI
pidAPI = oShell.Run( _
    "cmd /c cd /d """ & sDir & """ && python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8080 >> """ & sDir & "\logs\api.log"" 2>&1", _
    0, False)

' Aguarda API subir
WScript.Sleep 3000

' ----------------------------------------------------------
' 4. Inicia o Frontend Vite (porta 5173) — sem janela (0)
' ----------------------------------------------------------
Dim pidFront
pidFront = oShell.Run( _
    "cmd /c cd /d """ & sDir & "\frontend"" && npm run start >> """ & sDir & "\logs\frontend.log"" 2>&1", _
    0, False)

' ----------------------------------------------------------
' 5. Salva referência nos logs para o parar.bat usar
' ----------------------------------------------------------
' Registra timestamp de início
Dim oLog
Set oLog = oFSO.OpenTextFile(sDir & "\logs\inicio.log", 8, True)
oLog.WriteLine Now() & " — Mega APS iniciado (silencioso)"
oLog.Close

' Escreve marcador de que está rodando (conteúdo simbólico — PIDs não confiáveis via Run)
Dim oPid
Set oPid = oFSO.CreateTextFile(sPidFile, True)
oPid.WriteLine "iniciado_em=" & Now()
oPid.WriteLine "porta_api=8080"
oPid.WriteLine "porta_frontend=5173"
oPid.Close

' ----------------------------------------------------------
' 6. Abre o navegador após 4 segundos
' ----------------------------------------------------------
WScript.Sleep 4000
oShell.Run "http://localhost:5173", 1, False

WScript.Quit 0
