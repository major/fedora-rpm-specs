%global modname  atlassian
%global projname %{modname}-python-api
%global srcname %{modname}_python_api

%bcond tests 1
%bcond docs 1

Version:        5.0.7
%global forgeurl https://github.com/atlassian-api/%{projname}
%global tag %version
%forgemeta
Name:           python-%{projname}
Release:        %autorelease
Summary:        Python Atlassian REST API Wrapper

License:        Apache-2.0
URL:            %forgeurl
Source0:        %forgesource

BuildArch:      noarch

BuildRequires:  python3-devel
%if %{with tests}
BuildRequires:  python3-pytest
%endif
%if %{with docs}
BuildRequires:  python3-sphinx
%endif

%global _description %{expand:
The atlassian-python-api library provides a simple and convenient way to
interact with Atlassian products (such as Jira Service management, Jira
Software, Confluence, Bitbucket and apps Insight, X-Ray) using Python. It is
based on the official REST APIs of these products, as well as additional private
methods and protocols (such as xml+rpc and raw HTTP requests). This library can
be used to automate tasks, integrate with other tools and systems, and build
custom applications that interact with Atlassian products. It supports a wide
range of Atlassian products, including Jira, Confluence, Bitbucket, StatusPage
and others, and is compatible with both Atlassian Server and Cloud instances.

Overall, the atlassian-python-api is a useful tool for Python developers who
want to work with Atlassian products. It is well-documented and actively
maintained, and provides a convenient way to access the full range of
functionality offered by the Atlassian REST APIs.}

%description %_description

%package     -n python3-%{projname}
Summary:        %{summary}

%description -n python3-%{projname} %_description

%prep
%forgesetup

%generate_buildrequires
%pyproject_buildrequires -x kerberos -x oauth

%build
%pyproject_wheel

%if %{with docs}
PYTHONPATH=${PWD} sphinx-build-3 docs html
# Remove sphinx-build leftovers
rm -rf html/.{doctrees,buildinfo}
%endif

%install
%pyproject_install
%pyproject_save_files %{modname}

%check
%pyproject_check_import
%if %{with tests}
# test_oauth1_request_carries_rsa_sha1_signature - don't test insecure
# SHA-1 usage that is disabled in Fedora.
%pytest -k "not test_oauth1_request_carries_rsa_sha1_signature"
%endif

%files -n python3-%{projname} -f %{pyproject_files}
%license LICENSE
%doc README.rst
# The documentation is not big, so bundle it with the main package
%if %{with docs}
%doc html
%endif

%pyproject_extras_subpkg -n python3-%{projname} kerberos
%pyproject_extras_subpkg -n python3-%{projname} oauth

%changelog
%autochangelog
