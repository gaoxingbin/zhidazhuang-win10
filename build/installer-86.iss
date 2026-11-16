#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-86 installer
#endif
#define AppVersion "86.0"
[Setup]
AppId={{81858686-8686-4086-8686-202611150086
AppName=只打庄81858-86
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-86
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-86
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer86
OutputBaseFilename=ZhiDaZhuang81858-B-86-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-86.exe
[Files]
Source: "{#BuildRoot}\dist86\ZhiDaZhuang81858-B-86\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-86"; Filename: "{app}\ZhiDaZhuang81858-B-86.exe"
Name: "{autoprograms}\只打庄81858-86"; Filename: "{app}\ZhiDaZhuang81858-B-86.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-86.exe"; Description: "启动只打庄81858-86"; Flags: postinstall nowait skipifsilent
