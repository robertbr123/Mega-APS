; ============================================================
;  Mega APS — Script Inno Setup
;  Gera: MegaAPS-Instalador-v{versao}.exe
;
;  COMO COMPILAR:
;    Opção 1: Abrir este arquivo no Inno Setup Compiler (GUI)
;    Opção 2: ISCC.exe instalador.iss  (linha de comando)
;
;  ANTES DE COMPILAR:
;    - Atualizar AppVersao abaixo e o arquivo versao.txt
;    - Garantir que MegaAPS.exe foi compilado (compilar-exe.bat)
;    - Garantir que frontend\dist\ foi gerado (npm run build)
; ============================================================

; ── Lê a versão diretamente do versao.txt (fonte única da verdade) ──────────
#define AppVersaoFile FileOpen("versao.txt")
#define AppVersao     Trim(FileRead(AppVersaoFile))
#expr FileClose(AppVersaoFile)

#define AppNome      "Mega APS"
#define AppEditor    "Linket Tecnologia"
#define AppURL       "https://megaaps.linket.com.br"
#define AppSuporte   "suporte@linket.com.br"
#define AppExe       "MegaAPS.exe"
#define DirDestino   "C:\MegaAPS"
#define AppGUID      "{{F3A1C2D4-7E8B-4F9A-B2C3-D4E5F6A7B8C9}"

[Setup]
; ── Identificação ────────────────────────────────────────────────────────────
; ATENÇÃO: Nunca altere o AppId após o primeiro release público —
;          o Windows usa este GUID para reconhecer atualizações do mesmo produto.
AppId={#AppGUID}
AppName={#AppNome}
AppVersion={#AppVersao}
AppVerName={#AppNome} v{#AppVersao}
AppPublisher={#AppEditor}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}/suporte
AppUpdatesURL={#AppURL}
AppContact={#AppSuporte}
AppComments=Sistema de gestão da Atenção Primária à Saúde

; ── Diretório de instalação ───────────────────────────────────────────────────
DefaultDirName={#DirDestino}
DisableDirPage=yes

; ── Menu Iniciar ──────────────────────────────────────────────────────────────
DefaultGroupName={#AppNome}
DisableProgramGroupPage=yes

; ── Saída ─────────────────────────────────────────────────────────────────────
OutputDir=.
OutputBaseFilename=MegaAPS-Instalador-v{#AppVersao}

; ── Visual ────────────────────────────────────────────────────────────────────
SetupIconFile=icone.ico
WizardStyle=modern
WizardResizable=no
ShowLanguageDialog=no

; ── Compressão (máxima — LZMA2 multi-thread) ─────────────────────────────────
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
LZMANumBlockThreads=4

; ── Privilégios e compatibilidade ────────────────────────────────────────────
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=

; ── Requisitos mínimos ───────────────────────────────────────────────────────
MinVersion=10.0
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; ── Reinicialização: nunca forçar (sistema não precisa reiniciar) ─────────────
RestartIfNeededByRun=no
AlwaysRestart=no

; ── Verificacao de espaco minimo em disco (200 MB) ────────────────────────────
ExtraDiskSpaceRequired=209715200

; ── Desinstalador ─────────────────────────────────────────────────────────────
UninstallDisplayName={#AppNome} v{#AppVersao}
UninstallDisplayIcon={app}\icone.ico
CreateUninstallRegKey=yes

; ── Informações do instalador (mostradas no UAC e na tela de boas-vindas) ─────
VersionInfoVersion={#AppVersao}
VersionInfoCompany={#AppEditor}
VersionInfoDescription={#AppNome} — Instalador
VersionInfoProductName={#AppNome}
VersionInfoProductVersion={#AppVersao}
VersionInfoCopyright=Copyright © 2024-2026 {#AppEditor}

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel1=Bem-vindo ao instalador do [name]
WelcomeLabel2=Este assistente irá instalar o [name/ver] no seu computador.%n%nO sistema será instalado em C:\MegaAPS e atalhos serão criados na Área de Trabalho e no Menu Iniciar.%n%nRecomendamos fechar outros programas antes de continuar.%n%nClique em Avançar para continuar.
FinishedHeadingLabel=Instalação concluída com sucesso!
FinishedLabel=O [name] v{#AppVersao} foi instalado com sucesso em C:\MegaAPS.%n%nClique em Concluir. O sistema iniciará automaticamente e abrirá no navegador.
ClickFinish=Clique em &Concluir para fechar o instalador.
SelectDirLabel3=O [name] será instalado na pasta a seguir.
DiskSpaceWarningTitle=Espaço em disco insuficiente
DiskSpaceWarning=São necessários pelo menos %1 KB de espaço em disco.%n%nLibere espaço e tente novamente.

[CustomMessages]
ptbr.IniciarComWindows=Iniciar Mega APS automaticamente com o Windows (recomendado)
ptbr.CriarAtalhoDesktop=Criar atalho na Área de Trabalho
ptbr.InstalacaoNova=Nova instalação
ptbr.InstalacaoAtualizacao=Atualização da versão anterior detectada

[Tasks]
Name: "autostart";  Description: "{cm:IniciarComWindows}";  GroupDescription: "Inicialização:"; Flags: checkedonce
Name: "desktopicon"; Description: "{cm:CriarAtalhoDesktop}"; GroupDescription: "Atalhos adicionais:"; Flags: unchecked

[Files]
; ── Executável principal ──────────────────────────────────────────────────────
Source: "MegaAPS.exe";                DestDir: "{app}"; Flags: ignoreversion

; ── Scripts de manutenção ────────────────────────────────────────────────────
Source: "atualizar.bat";              DestDir: "{app}"; Flags: ignoreversion
Source: "parar.bat";                  DestDir: "{app}"; Flags: ignoreversion
Source: "run.bat";                    DestDir: "{app}"; Flags: ignoreversion

; ── Metadados do sistema ──────────────────────────────────────────────────────
Source: "requirements.txt";           DestDir: "{app}"; Flags: ignoreversion
Source: "versao.txt";                 DestDir: "{app}"; Flags: ignoreversion
Source: "icone.ico";                  DestDir: "{app}"; Flags: ignoreversion

; ── Backend Python ────────────────────────────────────────────────────────────
Source: "app\*";                      DestDir: "{app}\app"; Flags: ignoreversion recursesubdirs createallsubdirs

; ── Frontend compilado (dist gerado pelo vite build — não inclui src/node_modules) ──
Source: "frontend\dist\*";            DestDir: "{app}\frontend\dist"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "frontend\package.json";      DestDir: "{app}\frontend"; Flags: ignoreversion
Source: "frontend\package-lock.json"; DestDir: "{app}\frontend"; Flags: ignoreversion skipifsourcedoesntexist

; ── Licença e arquivos de trial iniciais ──────────────────────────────────────
Source: "licenca.trial";              DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist skipifsourcedoesntexist
Source: "licenca.install";            DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist skipifsourcedoesntexist

[Icons]
; ── Área de Trabalho (somente se tarefa marcada) ─────────────────────────────
Name: "{commondesktop}\{#AppNome}";                  Filename: "{app}\{#AppExe}"; IconFilename: "{app}\icone.ico"; Comment: "Iniciar o Mega APS"; Tasks: desktopicon

; ── Menu Iniciar ─────────────────────────────────────────────────────────────
Name: "{commonstartmenu}\{#AppNome}\Iniciar {#AppNome}";  Filename: "{app}\{#AppExe}"; IconFilename: "{app}\icone.ico"; Comment: "Iniciar o Mega APS"
Name: "{commonstartmenu}\{#AppNome}\Parar servidor";       Filename: "{app}\parar.bat"; Comment: "Encerrar o servidor Mega APS"
Name: "{commonstartmenu}\{#AppNome}\Desinstalar {#AppNome}"; Filename: "{uninstallexe}"; Comment: "Remover o Mega APS do computador"

[Registry]
; ── Adicionar/Remover Programas ───────────────────────────────────────────────
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "DisplayName";          ValueData: "{#AppNome}";           Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "DisplayVersion";       ValueData: "{#AppVersao}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "Publisher";            ValueData: "{#AppEditor}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "URLInfoAbout";         ValueData: "{#AppURL}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "HelpLink";             ValueData: "{#AppURL}/suporte"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "Contact";              ValueData: "{#AppSuporte}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "InstallLocation";      ValueData: "{app}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "UninstallString";      ValueData: "{uninstallexe}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: string; ValueName: "DisplayIcon";          ValueData: "{app}\icone.ico"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: dword;  ValueName: "EstimatedSize";        ValueData: "204800"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: dword;  ValueName: "NoModify";             ValueData: 1
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGUID}"; ValueType: dword;  ValueName: "NoRepair";             ValueData: 1

; ── Iniciar com o Windows (somente se tarefa marcada) ────────────────────────
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#AppNome}"; ValueData: """{app}\{#AppExe}"""; Flags: uninsdeletevalue; Tasks: autostart

; ── Registro próprio do produto (facilita scripts de manutenção) ──────────────
Root: HKLM; Subkey: "Software\{#AppEditor}\{#AppNome}"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}";         Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\{#AppEditor}\{#AppNome}"; ValueType: string; ValueName: "Version";     ValueData: "{#AppVersao}"
Root: HKLM; Subkey: "Software\{#AppEditor}\{#AppNome}"; ValueType: string; ValueName: "Executable";  ValueData: "{app}\{#AppExe}"

[Run]
; ── Inicia ao finalizar o instalador ─────────────────────────────────────────
Filename: "{app}\{#AppExe}"; Description: "Iniciar o {#AppNome} agora"; Flags: nowait postinstall skipifsilent runasoriginaluser

[UninstallRun]
; ── Para o servidor antes de desinstalar ─────────────────────────────────────
Filename: "{app}\parar.bat"; Flags: runhidden waituntilterminated; RunOnceId: "PararServidor"

[UninstallDelete]
; ── Arquivos gerados em tempo de execução (não monitorados pelo desinstalador) ─
Type: files;          Name: "{app}\licenca.cache"
Type: files;          Name: "{app}\licenca.ibge"
Type: files;          Name: "{app}\licenca.pubkey"
Type: files;          Name: "{app}\licenca.setup"
Type: files;          Name: "{app}\licenca.cidade"
Type: files;          Name: "{app}\licenca.cadastro_pendente"
Type: files;          Name: "{app}\.mega-setup-ok"
Type: files;          Name: "{app}\.secret_key"
Type: files;          Name: "{app}\users.db"
Type: files;          Name: "{app}\users.db-shm"
Type: files;          Name: "{app}\users.db-wal"
Type: files;          Name: "{app}\update.url"
Type: files;          Name: "{app}\indicadores.cache.json"
Type: filesandordirs; Name: "{app}\logs"
Type: filesandordirs; Name: "{app}\build"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\app\__pycache__"
Type: filesandordirs; Name: "{app}\frontend\node_modules"
Type: dirifempty;     Name: "{app}\frontend"
Type: dirifempty;     Name: "{app}"

[Code]
// ============================================================
//  Funções auxiliares
// ============================================================

// Lê a versão instalada atualmente (se houver) do registro
function VersaoInstalada(): String;
begin
  if not RegQueryStringValue(HKLM,
    'Software\{#AppEditor}\{#AppNome}', 'Version', Result) then
    Result := '';
end;

// Para qualquer instância em execução do Mega APS
procedure PararProcessoExistente();
var
  ResultCode: Integer;
begin
  if FileExists(ExpandConstant('{app}\parar.bat')) then
  begin
    Exec(ExpandConstant('{app}\parar.bat'), '', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
    Sleep(2000);
  end;
  Exec('taskkill.exe', '/F /IM MegaAPS.exe /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(1000);
end;

// ============================================================
//  Eventos do instalador
// ============================================================

function InitializeSetup(): Boolean;
begin
  Result := True;
  // Avisa se já houver versão instalada (atualização)
  if VersaoInstalada() <> '' then
    Log('Atualizando de v' + VersaoInstalada() + ' para v{#AppVersao}');
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  NeedsRestart := False;
  PararProcessoExistente();
  Result := '';
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
    Log('Instalacao concluida em: ' + ExpandConstant('{app}'));
end;

// ============================================================
//  Eventos do desinstalador
// ============================================================

function InitializeUninstall(): Boolean;
begin
  Result := MsgBox(
    'Tem certeza que deseja remover o Mega APS?' + #13#10#13#10 +
    'ATENCAO: Os dados do banco (usuarios, licenca) serao removidos.' + #13#10 +
    'Faca backup antes de continuar.',
    mbConfirmation, MB_YESNO) = IDYES;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
    PararProcessoExistente();
end;
