%global gem_name sequel

Name: rubygem-%{gem_name}
Version: 5.111.0
Release: 1%{?dist}
Summary: The Database Toolkit for Ruby
License: MIT
URL: http://sequel.jeremyevans.net
Source0: https://rubygems.org/gems/%{gem_name}-%{version}.gem
Requires: rubygem(bigdecimal)
BuildRequires: ruby(release)
BuildRequires: rubygems-devel
BuildRequires: ruby >= 1.9.2
BuildArch: noarch

%description
The Database Toolkit for Ruby.


%package doc
Summary: Documentation for %{name}
Requires: %{name} = %{version}-%{release}
BuildArch: noarch

%description doc
Documentation for %{name}.

%prep
gem unpack %{SOURCE0}

%setup -q -D -T -n  %{gem_name}-%{version}

gem spec %{SOURCE0} -l --ruby > %{gem_name}.gemspec

%build
# Create the gem as gem install only works on a gem file
gem build %{gem_name}.gemspec

# %%gem_install compiles any C extensions and installs the gem into ./%%gem_dir
# by default, so that we can move it into the buildroot in %%install
%gem_install

%install
mkdir -p %{buildroot}%{gem_dir}
cp -a .%{gem_dir}/* \
        %{buildroot}%{gem_dir}/


mkdir -p %{buildroot}%{_bindir}
cp -pa .%{_bindir}/* \
        %{buildroot}%{_bindir}/

find %{buildroot}%{gem_instdir}/bin -type f | xargs chmod a+x

# Run the test suite
%check
pushd .%{gem_instdir}

popd

%files
%dir %{gem_instdir}
%{_bindir}/sequel
%{gem_instdir}/bin/sequel
%{gem_libdir}
%exclude %{gem_cache}
%{gem_spec}
%doc %{gem_instdir}/MIT-LICENSE

%files doc
%doc %{gem_docdir}

%changelog
* Wed Dec 02 2026 Alejandro Pérez <alejandro.perez.torres@gmail.com> - 5.111.0-1
- Update to Sequel 5.111

* Mon Oct 05 2026 Alejandro Pérez <alejandro.perez.torres@gmail.com> - 5.109.0-1
- Updaded to sequel 5.109.0

* Wed Sep 16 2026 Alejandro Pérez <alejandro.perez.torres@gmail.com> - 5.108.0-1
- Updated to seqqel 5.108.0

* Fri Jul 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.105.0-11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Wed Jun 03 2026 Alejandro Perez <aeperezt@fedoraproject.org> - 5.105.0-10
- Upgrade to 5.105.0

* Tue May 26 2026 Alejandro Perez <aeperezt@fedoraproject.org> - 5.104.0-9
- Upgrate to 5.104.0

* Tue Jan 20 2026 Fedora Release Engineering <releng@fedoraproject.org> - 5.100.0-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Jan 07 2026 Alejandro Perez <aeperezt@fedoraproject.org> - 5.100.0-7
- Upgrate to 5.100.0

* Tue Nov 04 2025 Alejandro Perez <alejandro.perez.torres@gmail.com> - 5.98.0-6
- Upgrate to 5.98.0

* Tue Aug 05 2025 Alejandro Perez <alejandro.perez.torres@gmail.com> - 5.95.1-5
 - Fix date format
* Tue Aug 05 2025 Alejandro Perez <alejandro.perez.torres@gmail.com> - 5.95.1-4
 - Fix version mistmatch
* Tue Aug 05 2025 Alejandro Perez <alejandro.perez.torres@gmail.com> - 5.95.1-3
 - Fix date on chage log
* Tue Aug 05 2025 Alejandro Perez <alejandro.perez.torres@gmail.com> - 5.95.1-2
 - Fix change log
* Tue Aug 05 2025 Alejandro Perez <alejandro.perez.torres@gmail.com> - 5.95.1-1
 - Fix conflict
  Initial package
