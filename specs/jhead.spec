Name: jhead
Version: 3.08
Release: %autorelease
Summary: Tool for displaying EXIF data embedded in JPEG images
License: LicenseRef-Fedora-Public-Domain
URL: http://www.sentex.net/~mwandel/jhead/
Source0: https://codeload.github.com/Matthias-Wandel/jhead/tar.gz/refs/tags/%{version}#/jhead-%{version}.tar.gz
# Upstream fixes for memory errors on malformed files, committed after 3.08.
# https://github.com/Matthias-Wandel/jhead/issues/82
# https://github.com/Matthias-Wandel/jhead/issues/84
Patch0: 0001-Was-incorrectly-printing-list-of-many-for-gps-info-i.patch
# https://github.com/Matthias-Wandel/jhead/issues/94
Patch1: 0002-Fix-the-second-bug-reported-in-issue-94.patch
# https://github.com/Matthias-Wandel/jhead/issues/95
Patch2: 0003-Check-that-time-field-is-20-bytes-always-otherwise-i.patch
Patch3: 0004-Time-string-doesn-t-HAVE-to-be-null-terminated.patch
Requires: libjpeg-turbo-utils
BuildRequires: gcc
BuildRequires: make

%description
Jhead displays and manipulates the non-image portions of EXIF formatted
JPEG images, such as the images produced by most digital cameras.

%prep
%autosetup -p1

%build
make %{?_smp_mflags} CFLAGS="$RPM_OPT_FLAGS"

%install
%{__mkdir_p} ${RPM_BUILD_ROOT}/%{_bindir}
cp -p jhead ${RPM_BUILD_ROOT}/%{_bindir}
%{__mkdir_p} ${RPM_BUILD_ROOT}/%{_mandir}/man1/
cp -p jhead.1 ${RPM_BUILD_ROOT}/%{_mandir}/man1/

%files
%doc readme.txt usage.html changes.txt
%attr(0755,root,root) %{_bindir}/*
%{_mandir}/man?/*

%changelog
%autochangelog
