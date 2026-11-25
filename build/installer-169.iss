#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-169 installer
#endif
#define AppVersion "169.0"
[Setup]
AppId={{81858169-0169-4169-8169-202616980169
AppName=只打庄81858-169
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-169
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-169
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer169
OutputBaseFilename=ZhiDaZhuang81858-B-169-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-169.exe
[Files]
Source: "{#BuildRoot}\dist169\ZhiDaZhuang81858-B-169\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-169"; Filename: "{app}\ZhiDaZhuang81858-B-169.exe"
Name: "{autoprograms}\只打庄81858-169"; Filename: "{app}\ZhiDaZhuang81858-B-169.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-169.exe"; Description: "启动只打庄81858-169"; Flags: postinstall nowait skipifsilent
