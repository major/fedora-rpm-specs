%global modname pyramid
%global sum The Pyramid web application framework, a Pylons project
%global desc Pyramid is a small, fast, down-to-earth, open source Python web development\
framework. It makes real-world web application development and deployment more\
fun, more predictable, and more productive.

%global forgeurl https://github.com/Pylons/pyramid
%global commit 42cfb874a7a3ba8278f97bc0603930be7eac89de
%forgemeta

Name:           python-%{modname}
Version:        2.2
Release:        %autorelease -p
Summary:        %{sum}

License:        BSD-4-Clause
URL:            https://trypyramid.com/
#Source0:       %%pypi_source %%{modname}
Source:         %{forgesource}

BuildArch:      noarch

BuildRequires:  python3-devel

%description
%{desc}


%package -n python3-pyramid
Summary:        %{sum}

%description -n python3-pyramid
%{desc}


%prep
%forgeautosetup -p1

# Remove bundled egg info
# rm -rf %%{modname}.egg-info

%pyproject_patch_dependency coverage:ignore
%pyproject_patch_dependency pytest-cov:ignore

%generate_buildrequires
%pyproject_buildrequires -g testing


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files %{modname}

# Create the Python 3 executables.
for e in pserve prequest proutes pshell ptweens pviews pdistreport; do
    mv %{buildroot}/%{_bindir}/$e %{buildroot}/%{_bindir}/$e-%{python3_version};
    ln -s %{_bindir}/$e-%{python3_version} %{buildroot}/%{_bindir}/$e-3;
    ln -s %{_bindir}/$e-%{python3_version} %{buildroot}/%{_bindir}/$e
done;


%check
%pyproject_check_import
%pytest tests


%files -n python3-%{modname} -f %{pyproject_files}
%license LICENSE.txt
%doc README.rst
%{_bindir}/pdistreport-%{python3_version}
%{_bindir}/pdistreport-3
%{_bindir}/pdistreport
%{_bindir}/prequest-%{python3_version}
%{_bindir}/prequest-3
%{_bindir}/prequest
%{_bindir}/proutes-%{python3_version}
%{_bindir}/proutes-3
%{_bindir}/proutes
%{_bindir}/pserve-%{python3_version}
%{_bindir}/pserve-3
%{_bindir}/pserve
%{_bindir}/pshell-%{python3_version}
%{_bindir}/pshell-3
%{_bindir}/pshell
%{_bindir}/ptweens-%{python3_version}
%{_bindir}/ptweens-3
%{_bindir}/ptweens
%{_bindir}/pviews-%{python3_version}
%{_bindir}/pviews-3
%{_bindir}/pviews


%changelog
%autochangelog
