%bcond tests 1
# For testing/development purposes, it could make sense to do a mock build with
# --with network_tests --enable-network.
%bcond network_tests 0
# Break the circular dependency on self via azure-identity
%bcond bootstrap 0

Name:           python-msal
Version:        1.39.0
Release:        %autorelease
Summary:        Microsoft Authentication Library (MSAL) for Python

# SPDX
License:        MIT
URL:            https://github.com/AzureAD/microsoft-authentication-library-for-python
Source:         %{url}/archive/%{version}/microsoft-authentication-library-for-python-%{version}.tar.gz

BuildArch:      noarch

%if %{with tests}
BuildRequires:  python3dist(pytest)
%endif

%global _description %{expand:
The Microsoft Authentication Library for Python enables applications to
integrate with the Microsoft identity platform. It allows you to sign in users
or apps with Microsoft identities (Azure AD, Microsoft Accounts and Azure AD
B2C accounts) and obtain tokens to call Microsoft APIs such as Microsoft Graph
or your own APIs registered with the Microsoft identity platform. It is built
using industry standard OAuth2 and OpenID Connect protocols.}

%description %{_description}


%package -n python3-msal
Summary:        %{summary}

# As of MSAL 1.33, the broker extra now requires the closed-source
# https://pypi.org/project/pymsalruntime even on Linux. See:
#
# [Feature Request] Publish pymsalruntime's source distribution on PyPI
# https://github.com/AzureAD/microsoft-authentication-library-for-python/issues/811
#
# Missing license file in pymsalruntime wheel
# https://github.com/AzureAD/microsoft-authentication-library-for-python/issues/829
Obsoletes:      python3-msal+broker < 1.33.0-1

%description -n python3-msal %{_description}


%prep
%autosetup -n microsoft-authentication-library-for-python-%{version}

# Typically the breaking changes with cryptography is removing insecure
# things, and packages don't do a good job updating their pins.
%pyproject_patch_dependency cryptography:drop_upper

# - We can’t generate BR’s from a requirements file with “-e .” in it.
# - We don’t need or want to run benchmarks (tests/test_benchmark.py), so don’t
#   generate benchmarking dependencies.
# - We don’t need python-dotenv if we aren’t running network tests
sed --regexp-extended \
    --expression 's/^\-e/# &/' \
    --expression 's/^(pytest-benchmark|perf_baseline)\b/# &/' \
%if %{without network_tests}
    --expression 's/^(python-dotenv)\b/# &/' \
%if %{with bootstrap}
    --expression 's/^(azure-identity)\b/# &/' \
    --expression 's/^(azure-keyvault-secrets)\b/# &/' \
%endif
%endif
    requirements.txt | tee requirements-filtered.txt


%generate_buildrequires
%pyproject_buildrequires requirements-filtered.txt


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l msal


%check
# The msal.broker module requires the broker extra; that requires
# pymsalruntime, which we can’t package.
%pyproject_check_import -e msal.broker

%if %{with tests}
%if %{without network_tests}
# All of the following require network access:
k="${k-}${k+ and }not (MismatchingScopeTestCase and test_token_should_be_cached_with_response_scope)"
k="${k-}${k+ and }not (TestAcquireTokenByAuthorizationCodeWithClientClaims and test_cached_token_is_isolated_by_client_claims)"
k="${k-}${k+ and }not (TestAcquireTokenOnBehalfOfWithClientClaims and test_cached_token_is_isolated_by_client_claims)"
k="${k-}${k+ and }not (TestAuthority and test_unknown_host_wont_pass_instance_discovery)"
k="${k-}${k+ and }not (TestAuthority and test_wellknown_host_and_tenant)"
k="${k-}${k+ and }not (TestAuthority and test_wellknown_host_and_tenant_using_new_authority_builder)"
k="${k-}${k+ and }not (TestUserFicWithClientClaims and test_cached_token_is_isolated_by_client_claims)"
k="${k-}${k+ and }not TestApplicationForRefreshInBehaviors"
k="${k-}${k+ and }not TestAuthorityInternalHelperUserRealmDiscovery"
k="${k-}${k+ and }not TestCcsRoutingInfoTestCase"
k="${k-}${k+ and }not TestClientApplicationAcquireTokenSilentErrorBehaviors"
k="${k-}${k+ and }not TestClientApplicationAcquireTokenSilentFociBehaviors"
k="${k-}${k+ and }not TestClientApplicationForAuthorityMigration"
k="${k-}${k+ and }not TestClientApplicationWillGroupAccounts"
k="${k-}${k+ and }not TestClientCredentialGrant"
k="${k-}${k+ and }not TestRemoveTokensForClient"
k="${k-}${k+ and }not TestScopeDecoration"
k="${k-}${k+ and }not TestTelemetryMaintainingOfflineState"
k="${k-}${k+ and }not TestTelemetryOnClientApplication"
k="${k-}${k+ and }not TestTelemetryOnConfidentialClientApplication"
k="${k-}${k+ and }not TestTelemetryOnPublicClientApplication"
# Without network access, these even error during test collection!
ignore="${ignore-} --ignore=tests/test_cryptography.py"
ignore="${ignore-} --ignore=tests/test_e2e.py"
ignore="${ignore-} --ignore=tests/test_e2e_manual.py"
%if %{with bootstrap}
ignore="${ignore-} --ignore=tests/test_agentic_e2e.py"
ignore="${ignore-} --ignore=tests/test_fmi_e2e.py"
%endif
%else
# This test requires browser interaction.
k="${k-}${k+ and }not (SshCertTestCase and test_ssh_cert_for_user_should_work_with_any_account)"
# Obviously, the python-cryptography package may sometimes lag upstream.
k="${k-}${k+ and }not (CryptographyTestCase and test_should_be_run_with_latest_version_of_cryptography)"
%endif

# We don’t need or want to run benchmarks.
ignore="${ignore-} --ignore=tests/test_benchmark.py"

%pytest --disable-warnings tests ${ignore-} -k "${k-}" --verbose
%endif


%files -n python3-msal -f %{pyproject_files}
%doc README.md


%changelog
%autochangelog
