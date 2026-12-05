%global project dbus
%global goipath github.com/godbus/%{project}
%global forgeurl https://github.com/godbus/%{project}/
%global commit 4e46d5eb6d1926b98ce405d4909cf3588698ace5

# Needs a functional D-Bus install
%bcond_with check
%global debug_package %{nil}

%global goaltipaths github.com/godbus/%{project}/v5

%global golicenses LICENSE
%global godocs     _examples CONTRIBUTING.md README.md

%global common_description %{expand:
%{project} is a simple library that implements native Go client bindings for the
D-Bus message bus system.}

Version:        5.2.4

%if 0%{?buildtag:1}
%gometa
%global build_id %{lua:print((rpm.expand("%{buildtag}"):gsub("^%.copr", "")))}
Release:        %autorelease -s %{build_id}
%else
Release:        %autorelease
%gometa
%endif

Name:           %{goname}
Summary:        Native Go bindings for D-Bus
License:        BSD-2-Clause
URL:            %{gourl}
Source0:        %{gosource}

BuildRequires:  golang >= 1.20

%description %common_description

%gopkg

%prep
%goprep

%generate_buildrequires
%go_generate_buildrequires

%install
%gopkginstall

%if %{with check}
%check
%gocheck
%endif

%gopkgfiles

%changelog
%autochangelog
