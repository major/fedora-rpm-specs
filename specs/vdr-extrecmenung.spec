%global sname   extrecmenung
# The plugin ABI is expressed through vdr(abi); don't export private .so provides.
%global __provides_exclude_from ^%{vdr_libdir}/.*\\.so.*$

Name:           vdr-%{sname}
Version:        2.0.16
Release:        1%{?dist}
Summary:        Powerful next generation recordings menu replacement plugin for VDR

License:        GPL-2.0-or-later
URL:            https://gitlab.com/kamel5/extrecmenung
Source0:        %{url}/-/archive/v%{version}/%{sname}-v%{version}.tar.bz2
Source1:        %{name}.conf

BuildRequires:  make
BuildRequires:  gettext
BuildRequires:  gcc-c++
BuildRequires:  vdr-devel
Requires:       vdr(abi)%{?_isa} = %{vdr_apiversion}

%description
This plugin provides a powerful replacement for VDR's default
recordings menu entry.  It looks like the standard recordings menu, but
adds several functions, such as additional commands for "rename" and "move"
This is the next generation version based on the original "extrecmenu"

%prep
%autosetup -p1 -n %{sname}-v%{version}
iconv -f iso-8859-1 -t utf-8 HISTORY > HISTORY.utf8 ; mv HISTORY.utf8 HISTORY

%build
%make_build AUTOCONFIG=0

%install
%make_install

install -Dpm 644 %{SOURCE1} \
  $RPM_BUILD_ROOT%{_sysconfdir}/sysconfig/vdr-plugins.d/%{sname}.conf

%find_lang %{name} --all-name --with-man

%files -f %{name}.lang
%license COPYING
%doc HISTORY
%config(noreplace) %{_sysconfdir}/sysconfig/vdr-plugins.d/*.conf
%{vdr_libdir}/libvdr-%{sname}.so.%{vdr_apiversion}

%changelog
* Thu Dec 31 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.16-1
- Update 2.0.16
- Simplifying the calculation of recording length
- Adress "cRecordingInfo::SetData() is now deprecated" for VDR>=2.8.1
- Final update of the recordingslist
- Adapt to cRecordingsHandler::StateChanged() in VDR>=2.8.3
- Adapt to The "Edit recording" menu no longer shows actions if this is the destination
  of an ongoing cut, move or copy process in VDR>=2.8.3
- Added missing 'override' keywords
- Added missing calls to cRecordings::TouchUpdate()
- The "Edit recording" menu can now modify the value of the parental rating
- The new menu category mcRecordingDel is now used to mark the "Deleted recordings" menu VDR>=2.8.1
- Fixed an invalid lock sequence when deleting a recording that is currently being edited
- Removed leftover cMenuRecordings::path
- Opening a folder in the "Recordings" menu now selects the most recently played recording
- Now automatically updating items in the Recordings menu for ongoing recordings

* Wed Oct 07 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-9
- Rebuilt for new VDR 2.8.3 API version 14

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.15-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-7
- Rebuilt for new VDR 2.8.2 API version 13

* Mon Mar 23 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-6
- Rebuilt for new VDR 2.8.1 API version 12

* Mon Mar 09 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-5
- Fix invalid vdr(abi) dependency (do not include epoch)

* Mon Mar 02 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-4
- Fix invalid vdr(abi) dependency (do not include epoch)
- Fix FTI in rawhide (rhbz#2443538)

* Tue Feb 24 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-3
- Correct Tag version to 2.0.15
- Add epoch to allow install older version

* Mon Feb 09 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-2
- Rebuilt for new VDR API version 2.7.9

* Mon Feb 02 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.15-1
- Update 2.0.15

* Mon Jan 26 2026 Martin Gansser <martinkg@fedoraproject.org> - 2.0.14-7
- Rebuilt for new VDR API version 2.7.8

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.14-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Jul 25 2025 Martin Gansser <martinkg@fedoraproject.org> - 2.0.14-5
- Rebuilt for new VDR API version 2.7.7

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.14-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Sat Jun 21 2025 Martin Gansser <martinkg@fedoraproject.org> - 2.0.14-3
- Rebuilt for new VDR API version 2.7.6

* Tue May 27 2025 Martin Gansser <martinkg@fedoraproject.org> - 2.0.14-2
- Rebuilt for new VDR API version 2.7.5

* Wed May 14 2025 Martin Gansser <martinkg@fedoraproject.org> - 2.0.14-1
- Update 2.0.14

* Fri Feb 28 2025 Martin Gansser <martinkg@fedoraproject.org> - 2.0.13-3
- Rebuilt for new VDR API version 2.7.4

* Sun Jan 19 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.13-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Oct 09 2024 Martin Gansser <martinkg@fedoraproject.org> - 2.0.13-1
- Rebuilt for new VDR API version 2.7.2
- Update 2.0.13

* Fri Jul 26 2024 Miroslav Suchý <msuchy@redhat.com> - 2.0.12-6
- convert license to SPDX

* Sat Jul 20 2024 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.12-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Mon Jul 15 2024 Martin Gansser <martinkg@fedoraproject.org> - 2.0.12-4
- Rebuilt for new VDR API version 2.6.9

* Thu Jul 11 2024 Martin Gansser <martinkg@fedoraproject.org> - 2.0.12-3
- Rebuilt for new VDR API version 2.6.8

* Fri Apr 12 2024 Martin Gansser <martinkg@fedoraproject.org> - 2.0.12-2
- Rebuilt for new VDR API version

* Sun Mar 17 2024 Peter Bieringer <pb@bieringer.de> - 2.0.12-1
- Update to 2.0.12

* Fri Jan 26 2024 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-13
- Rebuilt for new VDR API version

* Fri Jan 05 2024 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-12
- Rebuilt for new VDR API version
- Add BR gettext for rawhide

* Sat Jul 22 2023 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.11-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Sat Jan 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.11-10
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Wed Dec 14 2022 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-9
- Rebuilt for new VDR API version

* Thu Dec 01 2022 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-8
- Rebuilt for new VDR API version

* Sat Jul 23 2022 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.11-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Feb 04 2022 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-6
- Rebuilt for new VDR API version

* Sat Jan 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.11-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Dec 30 2021 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-4
- Rebuilt for new VDR API version

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.11-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Wed Apr 28 2021 Martin Gansser <martinkg@fedoraproject.org> - 2.0.11-2
- Rebuilt for new VDR API version

* Tue Feb 02 2021 Peter Bieringer <pb@bieringer.de> - 2.0.11-1
- Update to 2.0.11 incl. dependency to vdr >= 2.4.6-6 to enable rename features based on EPG

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 2.0.10-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Sat Jan 16 2021 Peter Bieringer <pb@bieringer.de> - 2.0.10-1
- Update to 2.0.10

* Thu Jan 14 2021 Peter Bieringer <pb@bieringer.de> - 2.0.9-1
- Update to 2.0.9

* Tue Dec 29 2020 Peter Bieringer <pb@bieringer.de> - 2.0.5-3
- Remove %%defattr

* Tue Dec 29 2020 Peter Bieringer <pb@bieringer.de> - 2.0.5-2
- Add UTF-8 conversion for HISTORY

* Sun Dec 20 2020 Peter Bieringer <pb@bieringer.de> - 2.0.5-1
- First build
