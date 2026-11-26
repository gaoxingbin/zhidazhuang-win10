#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-186 installer
#endif
#define AppVersion "186.1"
[Setup]
AppId={{81858186-0186-4186-8186-202618680186
AppName=只打庄81858-186
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-186
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-186
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer186
OutputBaseFilename=ZhiDaZhuang81858-B-186.1-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-186.exe
[Files]
Source: "{#BuildRoot}\dist186\ZhiDaZhuang81858-B-186\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-186"; Filename: "{app}\ZhiDaZhuang81858-B-186.exe"
Name: "{autoprograms}\只打庄81858-186"; Filename: "{app}\ZhiDaZhuang81858-B-186.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-186.exe"; Description: "启动只打庄81858-186"; Flags: postinstall nowait skipifsilent
