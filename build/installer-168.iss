#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-168 installer
#endif
#define AppVersion "168.0"
[Setup]
AppId={{81858168-0168-4168-8168-202616880168
AppName=只打庄81858-168
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-168
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-168
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer168
OutputBaseFilename=ZhiDaZhuang81858-B-168-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-168.exe
[Files]
Source: "{#BuildRoot}\dist168\ZhiDaZhuang81858-B-168\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-168"; Filename: "{app}\ZhiDaZhuang81858-B-168.exe"
Name: "{autoprograms}\只打庄81858-168"; Filename: "{app}\ZhiDaZhuang81858-B-168.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-168.exe"; Description: "启动只打庄81858-168"; Flags: postinstall nowait skipifsilent
