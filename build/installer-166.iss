#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-166 installer
#endif
#define AppVersion "166.0"
[Setup]
AppId={{81858166-0166-4166-8166-202616680166
AppName=只打庄81858-166
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-166
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-166
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer166
OutputBaseFilename=ZhiDaZhuang81858-B-166-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-166.exe
[Files]
Source: "{#BuildRoot}\dist166\ZhiDaZhuang81858-B-166\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-166"; Filename: "{app}\ZhiDaZhuang81858-B-166.exe"
Name: "{autoprograms}\只打庄81858-166"; Filename: "{app}\ZhiDaZhuang81858-B-166.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-166.exe"; Description: "启动只打庄81858-166"; Flags: postinstall nowait skipifsilent
