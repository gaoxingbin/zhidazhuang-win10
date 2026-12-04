#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-522 installer
#endif
#define AppVersion "522.0"
[Setup]
AppId={{81858522-0522-4522-8522-202620080522
AppName=只打庄81858-522
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-522
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-522
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer522
OutputBaseFilename=ZhiDaZhuang81858-522-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-522.exe
[Files]
Source: "{#BuildRoot}\dist522\ZhiDaZhuang81858-522\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-522"; Filename: "{app}\ZhiDaZhuang81858-522.exe"
Name: "{autoprograms}\只打庄81858-522"; Filename: "{app}\ZhiDaZhuang81858-522.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-522.exe"; Description: "启动只打庄81858-522"; Flags: postinstall nowait skipifsilent
