"""Página de inicio: cada rol ve solo sus tarjetas y todas llevan a pantallas que puede abrir."""
import re

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.common.choices import RolSistema
from apps.identidad.infraestructura.repositorio_django import CuentaRepositorioImpl


def tarjetas(html):
    """Enlaces de las tarjetas del inicio (no los del menú superior)."""
    return re.findall(r'<a href="([^"]+)" class="card', html)


class InicioTests(TestCase):
    def cuenta(self, *roles):
        n = get_user_model().objects.count()
        cuenta = get_user_model().objects.create_user(f"p{n}@unsa.edu.pe", "Persona", f"7000000{n}", "clave123",
                                                      roles=list(roles))
        cuenta.sincronizar_acceso_panel()   # como al asignar el rol: el administrador entra a /admin/ (Políticas)
        CuentaRepositorioImpl().guardar(cuenta)
        return cuenta

    def test_sin_sesion_solo_invita_a_iniciar_sesion(self):
        r = self.client.get(reverse("home"))
        self.assertContains(r, reverse("identidad:login"))
        self.assertEqual(tarjetas(r.content.decode()), [])

    def test_cada_rol_puede_abrir_todas_sus_tarjetas(self):
        for rol in RolSistema.values:
            with self.subTest(rol=rol):
                self.client.force_login(self.cuenta(rol))
                enlaces = tarjetas(self.client.get(reverse("home")).content.decode())
                self.assertTrue(enlaces)
                for url in enlaces:
                    self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_el_solicitante_no_ve_las_tarjetas_del_personal(self):
        self.client.force_login(self.cuenta(RolSistema.SOLICITANTE))
        enlaces = tarjetas(self.client.get(reverse("home")).content.decode())
        for nombre in ("sanciones:lista", "perdidas:lista", "reportes:lista", "auditoria:lista",
                       "circulacion:entregas_hoy", "identidad:cuentas"):
            self.assertNotIn(reverse(nombre), enlaces)
        self.assertIn(reverse("reservas:mias"), enlaces)

    def test_menu_superior_no_ofrece_prestamos_al_administrador(self):
        """Circulación es solo del encargado: el admin no debe ver un enlace que le da 403."""
        self.client.force_login(self.cuenta(RolSistema.ADMINISTRADOR))
        self.assertNotContains(self.client.get(reverse("home")), reverse("circulacion:entregas_hoy"))

    def test_ya_no_manda_al_panel_de_circulacion(self):
        self.client.force_login(self.cuenta(RolSistema.ADMINISTRADOR))
        html = self.client.get(reverse("home")).content.decode()
        self.assertNotIn(reverse("admin:app_list", kwargs={"app_label": "circulacion"}), html)
        self.assertNotIn("panel de administración", html)
