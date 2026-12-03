import importlib.util
import tempfile
import unittest
from pathlib import Path
import hmac
import hashlib
from qr_v50 import crear_pase_v50, evaluar_v50
from control_servo_v50 import firma, validar_ack

p=Path(__file__).resolve().parent.parent/'firmware'/'seguro_v50.py'
spec=importlib.util.spec_from_file_location('protocolo_esp',p)
esp=importlib.util.module_from_spec(spec)
spec.loader.exec_module(esp)

class SeguroTest(unittest.TestCase):
    def setUp(self):
        self.key=b'k'*32
        self.r=esp.Reto(self.key,lambda n:b'z'*n)
        self.vid=b'20261202T120000_abcdef_0123456789'
    def orden(self,nonce):
        cuerpo=b'ABRIR|'+nonce+b'|'+self.vid
        return cuerpo+b'|'+firma(self.key,cuerpo)
    def test_firma_compatible(self):
        self.assertEqual(esp.firma(self.key,b'hola'),firma(self.key,b'hola'))
    def test_reto_un_solo_uso(self):
        n=self.r.emitir(100)
        d=self.orden(n)
        self.assertEqual(self.r.aceptar(d,101,lambda a,b:a-b),(b'ABRIR',n,self.vid))
        self.assertIsNone(self.r.aceptar(d,102,lambda a,b:a-b))
    def test_rechazo_sin_firma_o_vencido(self):
        n=self.r.emitir(100)
        self.assertIsNone(self.r.aceptar(b'ABRIR',101,lambda a,b:a-b))
        self.assertIsNone(self.r.aceptar(self.orden(n)[:-1]+b'Z',101,lambda a,b:a-b))
        self.assertIsNone(self.r.aceptar(self.orden(n),8101,lambda a,b:a-b))
    def test_ack_firmado(self):
        n=self.r.emitir(100)
        cuerpo=b'ACK|'+n+b'|'+self.vid+b'|APERTURA_ORDENADA'
        self.assertEqual(validar_ack(self.key,cuerpo+b'|'+esp.firma(self.key,cuerpo),n,self.vid),'APERTURA_ORDENADA')
        self.assertIsNone(validar_ack(self.key,cuerpo+b'|'+b'0'*64,n,self.vid))
    def test_pases_separados(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'pases.sqlite3'
            p,_=crear_pase_v50(1,db,100)
            self.assertEqual(evaluar_v50(['SD-V42-'+'A'*27],False,db,101),'FORMATO_INVALIDO')
            self.assertEqual(evaluar_v50([p],False,db,101),'AUTORIZADO_V50')
            self.assertEqual(evaluar_v50([p],False,db,101),'YA_UTILIZADO')
    def test_pase_caducado(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'pases.sqlite3'
            p,_=crear_pase_v50(1,db,100)
            self.assertEqual(evaluar_v50([p],False,db,160),'CADUCADO')

if __name__=='__main__':
    unittest.main()
