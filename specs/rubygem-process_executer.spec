# Generated from process_executer-1.1.0.gem by gem2rpm -*- rpm-spec -*-
%global gem_name process_executer

Name: rubygem-%{gem_name}
Version: 4.1.5
Release: %autorelease
Summary: An API for executing commands in a sub process
License: MIT
URL: https://github.com/main-branch/process_executer
Source0: https://rubygems.org/gems/%{gem_name}-%{version}.gem

# SOURCE1 contains the upstream tag of the project from github
# in particular this includes the spec directory which was not
# included in the gemfile.
Source1: https://github.com/main-branch/%{gem_name}/archive/v%{version}/%{gem_name}-%{version}.tar.gz

BuildRequires: ruby(release)
BuildRequires: rubygems-devel
BuildRequires: ruby >= 3.0.0
BuildRequires: rubygem(logger)
BuildRequires: rubygem(rspec)
BuildRequires: rubygem(track_open_instances)
# for tests
BuildRequires: procps-ng

BuildArch:     noarch

%description
An API for executing commands in a sub process.


%package doc
Summary: Documentation for %{name}
Requires: %{name} = %{version}-%{release}
BuildArch: noarch


%description doc
An API for executing commands in a sub process


%prep
%setup -q -n %{gem_name}-%{version}

# unpack only the spec files from SOURCE1.
tar zxf %{SOURCE1} --strip-components 1 \
    --exclude='%{gem_name}-%{version}/spec/tasks' \
    --exclude='%{gem_name}-%{version}/spec/process_executer_version_spec.rb' \
    %{gem_name}-%{version}/spec

# Skip coverage test formatter, not available and undesirable
sed -i \
  -e "/^require 'simplecov/d" \
  -e '/^if ci_build?/,/^end$/d' \
  -e '/^SimpleCov::RSpec\.start/d' \
  spec/spec_helper.rb

%build
# Create the gem as gem install only works on a gem file
gem build ../%{gem_name}-%{version}.gemspec

# %%gem_install compiles any C extensions and installs the gem into ./%%gem_dir
# by default, so that we can move it into the buildroot in %%install
%gem_install


%install
mkdir -p %{buildroot}%{gem_dir}
cp -a .%{gem_dir}/* \
        %{buildroot}%{gem_dir}/


%check
rspec -rspec_helper spec


%files
%dir %{gem_instdir}
%exclude %{gem_instdir}/LICENSE.txt
%exclude %{gem_instdir}/README.md
%exclude %{gem_instdir}/CHANGELOG.md
%exclude %{gem_instdir}/.yardopts
%{gem_libdir}
%exclude %{gem_cache}
%{gem_spec}
%doc README.md
%doc CHANGELOG.md
%license LICENSE.txt

%files doc
%doc %{gem_docdir}



%changelog
%autochangelog
