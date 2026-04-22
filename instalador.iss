; ============================================================
;  Mega APS — Script Inno Setup
;  Gera: MegaAPS-Instalador-v1.0.0.exe
;  Para compilar: abrir este arquivo no Inno Setup Compiler
; ============================================================

#define AppNome      "Mega APS"
#define AppVersao    "1.0.0"
#define AppEditor    "Linket Tecnologia"
#define AppURL       "https://megaaps.linket.com.br"
#define AppExe       "MegaAPS.exe"
#define DirDestino   "C:\MegaAPS"

[Setup]
; Identificação do instalador (GUID único — não alterar após o primeiro release)
AppId={{F3A1C2D4-7E8B-4F9A-B2C3-D4E5F6A7B8C9}
AppName={#AppNome}
AppVersion={#AppVersao}
AppVerName={#AppNome} v{#AppVersao}
AppPublisher={#AppEditor}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
AppUpdatesURL={#AppURL}

; Instalação silenciosa sem pedir confirmação de pasta
DefaultDirName={#DirDestino}
DisableDirPage=yes

; Sem grupo no menu iniciar (usamos atalho no Desktop direto)
DisableProgramGroupPage=yes

; Nome do instalador gerado
OutputDir=.
OutputBaseFilename=MegaAPS-Instalador-v{#AppVersao}

; Ícone do instalador
SetupIconFile=icone.ico

; Compressão máxima
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes

; Requer privilégios de administrador (para instalar em C:\ e registro do Windows)
PrivilegesRequired=admin

; Visual
WizardStyle=modern
WizardResizable=no

; Idioma
ShowLanguageDialog=no

; Versão mínima do Windows: Windows 10
MinVersion=10.0

; Não permitir instalação em modo de compatibilidade
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
; Mensagens personalizadas em português
WelcomeLabel1=Bem-vindo ao instalador do [name]
WelcomeLabel2=Este assistente irá instalar o [name/ver] no seu computador.%n%nO sistema será instalado em C:\MegaAPS e um atalho será criado na Área de Trabalho.%n%nClique em Avançar para continuar.
FinishedHeadingLabel=Instalação concluída!
FinishedLabel=O [name] foi instalado com sucesso.%n%nClique em Concluir para fechar o instalador. O sistema iniciará automaticamente.
ClickFinish=Clique em &Concluir para fechar o instalador.

[Tasks]
; Pergunta ao usuario se quer iniciar com o Windows
Name: "inicializacao"; Description: "Iniciar Mega APS automaticamente com o Windows"; GroupDescription: "Opcoes adicionais:"

[Files]
; Executável principal
Source: "MegaAPS.exe";           DestDir: "{app}"; Flags: ignoreversion

; Scripts de manutenção
Source: "atualizar.bat";         DestDir: "{app}"; Flags: ignoreversion
Source: "parar.bat";             DestDir: "{app}"; Flags: ignoreversion
Source: "run.bat";               DestDir: "{app}"; Flags: ignoreversion

; Metadados
Source: "requirements.txt";      DestDir: "{app}"; Flags: ignoreversion
Source: "versao.txt";            DestDir: "{app}"; Flags: ignoreversion
Source: "icone.ico";             DestDir: "{app}"; Flags: ignoreversion

; Backend Python (pasta app completa)
Source: "app\*";                 DestDir: "{app}\app"; Flags: ignoreversion recursesubdirs createallsubdirs

; Frontend compilado (apenas dist — não inclui src nem node_modules)
Source: "frontend\dist\*";       DestDir: "{app}\frontend\dist"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "frontend\package.json"; DestDir: "{app}\frontend"; Flags: ignoreversion
Source: "frontend\package-lock.json"; DestDir: "{app}\frontend"; Flags: ignoreversion skipifsourcedoesntexist

[Icons]
; Atalho na Área de Trabalho
Name: "{commondesktop}\{#AppNome}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\icone.ico"; Comment: "Iniciar o Mega APS"

; Atalho no Menu Iniciar
Name: "{commonstartmenu}\{#AppNome}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\icone.ico"; Comment: "Iniciar o Mega APS"

; Atalho para parar o servidor
Name: "{commonstartmenu}\{#AppNome} — Parar servidor"; Filename: "{app}\parar.bat"; Comment: "Encerrar o servidor Mega APS"

[Registry]
; Entrada em Adicionar/Remover Programas
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "DisplayName";          ValueData: "{#AppNome}"; Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "DisplayVersion";       ValueData: "{#AppVersao}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "Publisher";            ValueData: "{#AppEditor}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "URLInfoAbout";         ValueData: "{#AppURL}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "InstallLocation";      ValueData: "{app}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "UninstallString";      ValueData: "{uninstallexe}"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: string;  ValueName: "DisplayIcon";          ValueData: "{app}\icone.ico"
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: dword;   ValueName: "NoModify";             ValueData: 1
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppNome}"; ValueType: dword;   ValueName: "NoRepair";             ValueData: 1

; Iniciar com o Windows (apenas se o usuário marcou a opção)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#AppNome}"; ValueData: """{app}\{#AppExe}"""; Flags: uninsdeletevalue; Tasks: inicializacao

[Run]
; Inicia o Mega APS ao finalizar o instalador
Filename: "{app}\{#AppExe}"; Description: "Iniciar o {#AppNome} agora"; Flags: nowait postinstall skipifsilent runasoriginaluser

[UninstallRun]
; Para o servidor antes de desinstalar
Filename: "{app}\parar.bat"; Flags: runhidden waituntilterminated; RunOnceId: "PararServidor"

[UninstallDelete]
; Remove arquivos gerados em tempo de execução que o desinstalador não apaga automaticamente
Type: files;     Name: "{app}\licenca.cache"
Type: files;     Name: "{app}\licenca.ibge"
Type: files;     Name: "{app}\licenca.install"
Type: files;     Name: "{app}\licenca.pubkey"
Type: files;     Name: "{app}\licenca.setup"
Type: files;     Name: "{app}\licenca.cidade"
Type: files;     Name: "{app}\licenca.trial"
Type: files;     Name: "{app}\licenca.cadastro_pendente"
Type: files;     Name: "{app}\.mega-setup-ok"
Type: files;     Name: "{app}\.secret_key"
Type: files;     Name: "{app}\users.db"
Type: files;     Name: "{app}\update.url"
Type: files;     Name: "{app}\indicadores.cache.json"
Type: filesandordirs; Name: "{app}\logs"
Type: filesandordirs; Name: "{app}\build"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\frontend\node_modules"
Type: dirifempty; Name: "{app}"

[Code]
// Verifica se o Mega APS já está rodando antes de instalar/desinstalar
function PararProcessoExistente(): Boolean;
var
  ResultCode: Integer;
begin
  // Tenta parar graciosamente via parar.bat
  if FileExists(ExpandConstant('{app}\parar.bat')) then
  begin
    Exec(ExpandConstant('{app}\parar.bat'), '', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
    Sleep(2000);
  end;
  // Força encerramento do processo MegaAPS.exe se ainda estiver rodando
  Exec('taskkill.exe', '/F /IM MegaAPS.exe /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(1000);
  Result := True;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  PararProcessoExistente();
  Result := '';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
    PararProcessoExistente();
end;
