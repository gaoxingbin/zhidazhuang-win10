#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-102 installer
#endif
#define AppVersion "102.0"
[Setup]
AppId={{81858102-0102-4102-8102-202611170102
AppName=只打庄81858-102
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-102
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-102
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer102
OutputBaseFilename=ZhiDaZhuang81858-B-102-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-102.exe
[Files]
Source: "{#BuildRoot}\dist102\ZhiDaZhuang81858-B-102\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-102"; Filename: "{app}\ZhiDaZhuang81858-B-102.exe"
Name: "{autoprograms}\只打庄81858-102"; Filename: "{app}\ZhiDaZhuang81858-B-102.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-102.exe"; Description: "启动只打庄81858-102"; Flags: postinstall nowait skipifsilent
