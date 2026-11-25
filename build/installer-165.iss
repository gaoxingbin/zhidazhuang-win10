#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-165 installer
#endif
#define AppVersion "165.0"
[Setup]
AppId={{81858165-0165-4165-8165-202616580165
AppName=只打庄81858-165
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-165
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-165
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer165
OutputBaseFilename=ZhiDaZhuang81858-B-165-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-165.exe
[Files]
Source: "{#BuildRoot}\dist165\ZhiDaZhuang81858-B-165\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-165"; Filename: "{app}\ZhiDaZhuang81858-B-165.exe"
Name: "{autoprograms}\只打庄81858-165"; Filename: "{app}\ZhiDaZhuang81858-B-165.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-165.exe"; Description: "启动只打庄81858-165"; Flags: postinstall nowait skipifsilent
