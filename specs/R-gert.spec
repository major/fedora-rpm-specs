Name:           R-gert
Version:        %R_rpm_version 2.5.0
Release:        %autorelease
Summary:        Simple Git Client for R

License:        MIT
URL:            %cran_url
Source:         %cran_source

# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  R-devel
BuildRequires:  (pkgconfig(libgit2) >= 1.9 with pkgconfig(libgit2) < 2.0~)

%description
Simple git client for R based on 'libgit2' with support for SSH and HTTPS
remotes. All functions in 'gert' use basic R data types (such as vectors
and data-frames) for their arguments and return values. User credentials
are shared with command line 'git' through the git-credential store and ssh
keys stored on disk or ssh-agent.

%prep
%autosetup -c

%generate_buildrequires
%R_buildrequires

%build

%install
export USE_SYSTEM_LIBGIT2=1
%R_install
%R_save_files

%check
%R_check \--no-examples

%files -f %{R_files}

%changelog
%autochangelog
