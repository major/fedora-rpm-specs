# Generated from net-ftp-0.3.9.gem by gem2rpm -*- rpm-spec -*-
%global	gem_name	net-ftp

Name:		rubygem-%{gem_name}

Version:	0.3.9
Release:	2%{?dist}
Summary:	Support for the File Transfer Protocol
License:	Ruby OR BSD-2-Clause
URL:		https://github.com/ruby/net-ftp
Source0:	https://rubygems.org/gems/%{gem_name}-%{version}.gem
Source1:	%{gem_name}-%{version}-test-missing-files.tar.gz
# SOURCE1 is created by $ bash %%SOURCE2 %%version
Source2:	%{gem_name}-create-missing-test-files.sh

BuildRequires:	ruby(release)
BuildRequires:	rubygems-devel
BuildRequires:	ruby-bundled-gems
BuildRequires:	rubygem(test-unit)
BuildArch:		noarch

%description
Support for the File Transfer Protocol.

%package	doc
Summary:	Documentation for %{name}
Requires:	%{name} = %{version}-%{release}
BuildArch:	noarch

%description doc
Documentation for %{name}.

%prep
%setup -q -n %{gem_name}-%{version} -a 1

%build
gem build ../%{gem_name}-%{version}.gemspec
%gem_install

%install
mkdir -p %{buildroot}%{gem_dir}
cp -a .%{gem_dir}/* \
	%{buildroot}%{gem_dir}/

rm -f %{buildroot}%{gem_cache}
pushd %{buildroot}%{gem_instdir}
rm -rf \
	.github/ \
	.gitignore \
	Gemfile \
	Rakefile \
	%{gem_name}.gemspec \
	%{nil}
popd

# Avoid conflict with net-ftp coming from ruby-bundled-gems
# before ruby4.1 for now:
# With upcoming ruby4.1 net/ftp will be removed from bundled gems:
# after that the following is no longer needed.
if [ -f %{gem_spec} ] ; then
	cp -p %{gem_spec} %{buildroot}%{gem_spec}
fi

%check
cp -a %{gem_name}-%{version}/test/ .%{gem_instdir}
pushd .%{gem_instdir}
env RUBYLIB=$(pwd)/lib:$(pwd)/test/lib \
	ruby -e \
	'require "helper"; Dir.glob("./test/**/test_*.rb"){|f| require f}'
popd

%files
%dir	%{gem_instdir}
%license	%{gem_instdir}/BSDL
%license	%{gem_instdir}/COPYING
%license	%{gem_instdir}/LICENSE.txt
%doc		%{gem_instdir}/README.md
%{gem_libdir}
%{gem_spec}

%files doc
%doc	%{gem_docdir}

%changelog
* Sun Nov 29 2026 Mamoru TASAKA <mtasaka@fedoraproject.org> - 0.3.9-2
- Correct License tag

* Tue Nov 17 2026 Mamoru TASAKA <mtasaka@fedoraproject.org> - 0.3.9-1
- Initial package
