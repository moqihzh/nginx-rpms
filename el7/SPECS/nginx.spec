%{!?nginxver: %global nginxver 1.31.11}
%{!?nginxpkgrel: %global nginxpkgrel 1}

# EL7 ships rpm 4.11, OpenSSL 1.0.2, PCRE 8, and systemd 219.
# Epoch matches the EL and nginx.org packages so 1.31 upgrades them.
Name:           nginx
Epoch:          1
Version:        %{nginxver}
Release:        %{nginxpkgrel}%{?dist}
Summary:        High performance HTTP and reverse proxy server
License:        BSD-2-Clause
URL:            https://nginx.org/
Source0:        https://nginx.org/download/nginx-%{version}.tar.gz
Source1:        nginx.service
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  redhat-rpm-config
BuildRequires:  openssl-devel
BuildRequires:  pcre-devel
BuildRequires:  zlib-devel
BuildRequires:  systemd
Requires(pre):  shadow-utils

%description
nginx is an HTTP and reverse proxy server and a generic TCP/UDP proxy server.

%prep
%autosetup -n nginx-%{version}

%build
%include %{nginx_configure}
make %{?_smp_mflags}

%install
make install DESTDIR=%{buildroot}
install -Dpm 0644 objs/nginx.8 %{buildroot}%{_mandir}/man8/nginx.8
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_unitdir}/nginx.service
install -d -m 0755 %{buildroot}%{_libdir}/nginx/modules
install -d -m 0755 %{buildroot}/var/log/nginx
install -d -m 0750 %{buildroot}/var/cache/nginx
install -d -m 0750 %{buildroot}/var/cache/nginx/{client_temp,proxy_temp,fastcgi_temp,uwsgi_temp,scgi_temp}

%pre
getent group nginx >/dev/null || groupadd -r nginx
getent passwd nginx >/dev/null || useradd -r -g nginx -d %{_datadir}/nginx -s /sbin/nologin -c "nginx web server" nginx

%post
%systemd_post nginx.service
# preset leaves nginx disabled. Enable it on install and upgrade.
systemctl enable nginx.service >/dev/null 2>&1 || :

%preun
%systemd_preun nginx.service

%postun
%systemd_postun_with_restart nginx.service

%files
%license LICENSE
%doc README.md
%{_sbindir}/nginx
%dir %{_libdir}/nginx
%dir %{_libdir}/nginx/modules
%{_datadir}/nginx/
%{_mandir}/man8/nginx.8*
%dir %{_sysconfdir}/nginx
%config(noreplace) %{_sysconfdir}/nginx/*
%{_unitdir}/nginx.service
%dir /var/log/nginx
%dir %attr(0750,nginx,nginx) /var/cache/nginx
%dir %attr(0750,nginx,nginx) /var/cache/nginx/client_temp
%dir %attr(0750,nginx,nginx) /var/cache/nginx/proxy_temp
%dir %attr(0750,nginx,nginx) /var/cache/nginx/fastcgi_temp
%dir %attr(0750,nginx,nginx) /var/cache/nginx/uwsgi_temp
%dir %attr(0750,nginx,nginx) /var/cache/nginx/scgi_temp

%changelog
* Sat Dec 12 2026 nginx-rpms contributors - 1.31.11-1
- Update to nginx 1.31.11

* Sun Nov 29 2026 nginx-rpms contributors - 1.31.10-1
- Update to nginx 1.31.10

* Thu Nov 19 2026 nginx-rpms contributors - 1.31.9-1
- Update to nginx 1.31.9
- Enable nginx.service on install and upgrade

* Tue Nov 17 2026 nginx-rpms contributors - 1.31.8-1
- Package nginx for Enterprise Linux 7
