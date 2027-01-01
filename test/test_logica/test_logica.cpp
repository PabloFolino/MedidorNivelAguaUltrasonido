// Pruebas de src/logica.h en la PC:  pio test -e pruebas
#include <unity.h>
#include "logica.h"

void setUp() {}
void tearDown() {}

void test_pulso() {
  for (const TipoSensor &s : SENSORES) {
    TEST_ASSERT_TRUE(isnan(pulsoACm(0, s.minimoCm)));
    TEST_ASSERT_TRUE(isnan(pulsoACm(100, s.minimoCm)));      // 1,7 cm: fuera de alcance
    TEST_ASSERT_TRUE(isnan(pulsoACm(23300, s.minimoCm)));    // 401,7 cm: fuera de alcance
    TEST_ASSERT_FLOAT_WITHIN(0.01f, 65.0f, pulsoACm(3770, s.minimoCm));
  }
}

void test_sensores() {
  const TipoSensor *hc = buscarSensor("HC-SR04"), *jsn = buscarSensor("JSN-SR04T");
  TEST_ASSERT_NOT_NULL(hc);
  TEST_ASSERT_NOT_NULL(jsn);
  TEST_ASSERT_NULL(buscarSensor(""));
  TEST_ASSERT_NULL(buscarSensor("hc-sr04"));
  TEST_ASSERT_EQUAL(10, hc->trigUs);
  TEST_ASSERT_EQUAL(20, jsn->trigUs);
  TEST_ASSERT_FLOAT_WITHIN(0.01f, 23.0f, pulsoACm(1334, hc->minimoCm));
  TEST_ASSERT_TRUE(isnan(pulsoACm(1334, jsn->minimoCm)));    // 23 cm: zona ciega
  TEST_ASSERT_TRUE(medidasValidas(140, 24, hc->minimoCm));
  TEST_ASSERT_FALSE(medidasValidas(140, 24, jsn->minimoCm));
  TEST_ASSERT_TRUE(medidasValidas(140, 25, jsn->minimoCm));
}

void test_mediana() {
  uint8_t v;
  float a[] = {65, 300, 64, 66, 65.5f};        // un eco falso no la mueve
  TEST_ASSERT_EQUAL_FLOAT(65.5f, medianaValida(a, 5, 3, &v));
  TEST_ASSERT_EQUAL(5, v);
  float b[] = {NAN, 70, 60, NAN, 65};
  TEST_ASSERT_EQUAL_FLOAT(65, medianaValida(b, 5, 3, &v));
  TEST_ASSERT_EQUAL(3, v);
  float c[] = {40, NAN, 10, 30, 20};           // cantidad par: promedio de los dos del medio
  TEST_ASSERT_EQUAL_FLOAT(25, medianaValida(c, 5, 3, &v));
  float d[] = {NAN, 70, NAN, NAN, 65};
  TEST_ASSERT_TRUE(isnan(medianaValida(d, 5, 3, &v)));
}

void test_porcentaje() {
  TEST_ASSERT_EQUAL_FLOAT(75, porcentajeLleno(140, 40, 65));
  TEST_ASSERT_EQUAL_FLOAT(100, porcentajeLleno(140, 40, 30));
  TEST_ASSERT_EQUAL_FLOAT(0, porcentajeLleno(140, 40, 150));
  TEST_ASSERT_TRUE(isnan(porcentajeLleno(140, 40, NAN)));
  TEST_ASSERT_TRUE(isnan(porcentajeLleno(100, 100, 100)));
  TEST_ASSERT_TRUE(isnan(porcentajeLleno(100, 120, 110)));
}

void test_reintentos() {
  const uint32_t s[] = {0, 5, 10, 30, 60, 300, 300};
  for (int i = 0; i < 7; i++) TEST_ASSERT_EQUAL_UINT32(s[i] * 1000, esperaReintentoMs(i));
  TEST_ASSERT_EQUAL_UINT32(300000, esperaReintentoMs(65535));
}

void test_registro() {
  Registro r = armarRegistro(1800000000UL, 65.04f, 74.96f, true, false);
  TEST_ASSERT_EQUAL_UINT16(650, r.mm);
  TEST_ASSERT_EQUAL_UINT16(7496 | NIVEL_HORA_CONFIRMADA, r.nivel);
  r = armarRegistro(1, NAN, NAN, false, true);
  TEST_ASSERT_EQUAL_UINT16(0xFFFF, r.mm);
  TEST_ASSERT_EQUAL_UINT16(NIVEL_SIN_LECTURA | NIVEL_ARRANQUE, r.nivel);
}

void test_textos() {
  TEST_ASSERT_TRUE(ipValida("192.168.6.1"));
  const char *malas[] = {"", "192.168.6", "192.168.6.256", "192.168.6.0", "192.168.6.255", "192.168.6.1.1", "a.b.c.d", "0.0.0.1", "192.168..1"};
  for (const char *m : malas) TEST_ASSERT_FALSE_MESSAGE(ipValida(m), m);
  TEST_ASSERT_TRUE(nombreDeRedValido("tanque-secundario", 24, false));
  TEST_ASSERT_TRUE(nombreDeRedValido("ar.pool.ntp.org", 63, true));
  TEST_ASSERT_FALSE(nombreDeRedValido("ar.pool.ntp.org", 24, false));
  TEST_ASSERT_FALSE(nombreDeRedValido("-tanque", 24, false));
  TEST_ASSERT_FALSE(nombreDeRedValido("tan que", 24, false));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_pulso);
  RUN_TEST(test_sensores);
  RUN_TEST(test_mediana);
  RUN_TEST(test_porcentaje);
  RUN_TEST(test_reintentos);
  RUN_TEST(test_registro);
  RUN_TEST(test_textos);
  return UNITY_END();
}
