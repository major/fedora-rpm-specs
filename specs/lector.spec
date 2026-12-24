# Upstream has not tagged a release since 2019; 0.5.1 cannot open Markdown or text files
%global commit 1b1d87739a8c14e0e22009435350b155fc3e3b77
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate 20211224

Name:		lector
Version:	0.5.1^%{commitdate}git%{shortcommit}
Release:	%autorelease
Summary:	Ebook reader and collection manager

License:	GPL-3.0-or-later AND GPL-3.0-only AND BSD-2-Clause
URL:		https://github.com/BasioMeusPuga/Lector
Source:		%{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz

# Use a version that Python packaging accepts
Patch:		0001-use-a-valid-version.patch
# imghdr was removed in Python 3.13
Patch:		0002-replace-imghdr.patch
# The old PyMuPDF names were removed
Patch:		0003-use-current-pymupdf-names.patch
# PDF files without a creation date could not be added
Patch:		0004-accept-pdf-without-creation-date.patch
# Fedora-specific: use the system rarfile module
Patch:		0005-use-system-rarfile.patch

BuildArch:	noarch

BuildRequires:	desktop-file-utils
BuildRequires:	hicolor-icon-theme
BuildRequires:	libappstream-glib
BuildRequires:	python3-devel
BuildRequires:	python3-PyQt5 >= 5.10.1
BuildRequires:	python3dist(lxml) >= 4.3
BuildRequires:	python3dist(markdown) >= 3.0.1
BuildRequires:	python3dist(pymupdf) >= 1.24.3
BuildRequires:	python3dist(rarfile)
BuildRequires:	python3dist(textile) >= 3.0.4
BuildRequires:	python3dist(xmltodict) >= 0.11
Requires:	hicolor-icon-theme
Requires:	python3dist(lxml) >= 4.3
Requires:	python3dist(pymupdf) >= 1.24.3
Requires:	python3-PyQt5 >= 5.10.1
Requires:	python3dist(rarfile)
Requires:	python3dist(xmltodict) >= 0.11
Recommends:	python3dist(markdown) >= 3.0.1
Recommends:	python3dist(textile) >= 3.0.4
Recommends:	unrar
Provides:	bundled(kindleunpack) = 0.82

%description
Lector is an ebook reader and collection manager. It offers a full-screen
distraction-free view, document highlighting and annotations, a built-in
dictionary, bookmarks, and multiple profiles for changing the way the books
are presented. Lector can also edit metadata, so you can correct information
about the books, and add keywords to make them easier to find.

It supports the following file formats:

* PDF
* EPUB
* FictionBook (.fb2)
* Mobipocket (.mobi)
* Amazon Kindle (.azw, .azw3, .azw4)
* Comic book archives (.cbr, .cbz)
* Markdown
* Plain text

%prep
%autosetup -p1 -n Lector-%{commit}
rm -r lector/rarfile
# The modules are not run directly, so they need no shebang or executable bit
find lector -name '*.py' -exec chmod -x '{}' + -exec sed -i '1{/^#!/d}' '{}' +

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l lector

install -D -p -m 0644 lector/resources/raw/io.github.BasioMeusPuga.Lector.metainfo.xml -t %{buildroot}%{_metainfodir}/
# scalable icons directory should only be used for scalable (vector) image formats
# https://github.com/BasioMeusPuga/Lector/issues/138
mkdir -p %{buildroot}/%{_datadir}/icons/hicolor/512x512/apps/
mv  %{buildroot}/%{_datadir}/icons/hicolor/scalable/apps/Lector.png  %{buildroot}/%{_datadir}/icons/hicolor/512x512/apps/Lector.png

%check
# python-djvulibre is orphaned
%pyproject_check_import -e lector.parsers.djvu
desktop-file-validate %{buildroot}/%{_datadir}/applications/io.github.BasioMeusPuga.Lector.desktop
appstream-util validate-relax --nonet %{buildroot}/%{_metainfodir}/io.github.BasioMeusPuga.Lector.metainfo.xml

%files -f %{pyproject_files}
# some resource files in lector/resources/raw/ are installed twice
# https://github.com/BasioMeusPuga/Lector/issues/63
%exclude %{python3_sitelib}/lector/resources/raw
%doc      AUTHORS  README.md
%{_bindir}/%{name}
%{_datadir}/applications/io.github.BasioMeusPuga.Lector.desktop
%{_datadir}/icons/hicolor/512x512/apps/Lector.png
%{_metainfodir}/io.github.BasioMeusPuga.Lector.metainfo.xml

%changelog
%autochangelog
