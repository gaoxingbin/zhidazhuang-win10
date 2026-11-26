#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-182 installer
#endif
#define AppVersion "182.0"
[Setup]
AppId={{81858182-0182-4182-8182-202618280182
AppName=只打庄81858-182
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-182
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-182
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer182
OutputBaseFilename=ZhiDaZhuang81858-B-182-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-182.exe
[Files]
Source: "{#BuildRoot}\dist182\ZhiDaZhuang81858-B-182\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-182"; Filename: "{app}\ZhiDaZhuang81858-B-182.exe"
Name: "{autoprograms}\只打庄81858-182"; Filename: "{app}\ZhiDaZhuang81858-B-182.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-182.exe"; Description: "启动只打庄81858-182"; Flags: postinstall nowait skipifsilent
