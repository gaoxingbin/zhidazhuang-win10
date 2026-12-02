#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-218 installer
#endif
#define AppVersion "218.0"
[Setup]
AppId={{81858218-0218-4218-8218-202620080218
AppName=只打庄81858-218
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-218
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-218
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer218
OutputBaseFilename=ZhiDaZhuang81858-B-218-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-218.exe
[Files]
Source: "{#BuildRoot}\dist218\ZhiDaZhuang81858-B-218\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-218"; Filename: "{app}\ZhiDaZhuang81858-B-218.exe"
Name: "{autoprograms}\只打庄81858-218"; Filename: "{app}\ZhiDaZhuang81858-B-218.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-218.exe"; Description: "启动只打庄81858-218"; Flags: postinstall nowait skipifsilent
