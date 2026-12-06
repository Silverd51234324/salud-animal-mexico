# Despliegue de Salud Animal México

## Arquitectura prevista

Ubuntu 24.04 LTS x86-64 en EC2, PostgreSQL en la misma instancia y un bucket S3 privado en `us-east-1`. Nginx recibe HTTP en 80. Enruta `/` a Streamlit en 8501 y `/api/` a FastAPI en 8000. Los dos servicios y PostgreSQL en 5432 escuchan en loopback. Limitar SSH en 22 a la IP administrativa y HTTP a las IP autorizadas para la primera prueba. Para publicación abierta, configurar y verificar HTTPS con un nombre DNS antes de ampliar el acceso.

Estimación base con 730 horas activas. Una EC2 t3.small a USD 0.0209/h cuesta USD 15.26. IPv4 a USD 0.005/h cuesta USD 3.65. EBS gp3 de 20 GiB cuesta USD 1.60. El total base es USD 20.51 al mes, más S3, solicitudes, posibles transferencias, impuestos y respaldos. Usar créditos de CPU en modo Standard para evitar cargos por excedentes.

[EC2 T3](https://aws.amazon.com/ec2/instance-types/t3/) · [IPv4](https://aws.amazon.com/vpc/pricing/) · [EBS](https://aws.amazon.com/ebs/pricing/) · [S3](https://aws.amazon.com/s3/pricing/)

## Aprovisionamiento desde CloudShell

En EC2 → Pares de claves, crear o elegir un par en US East (N. Virginia). Guardar la llave privada en la computadora. Subir únicamente `deploy/infraestructura.json` a CloudShell con **Actions → Upload file**. Desde CloudShell en esa región:

```bash
(
  set -e
  export AWS_DEFAULT_REGION=us-east-1
  read -rp 'Nombre del par de claves EC2: ' key
  read -rp 'IPv4 publica de tu computadora (sin /32): ' ip
  vpc=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
  subnet=$(aws ec2 describe-subnets --filters "Name=vpc-id,Values=$vpc" Name=default-for-az,Values=true --query 'Subnets[0].SubnetId' --output text)
  [[ "$vpc" == vpc-* && "$subnet" == subnet-* ]] || { echo 'No se encontro la red predeterminada'; exit 1; }
  aws cloudformation validate-template --template-body file://infraestructura.json --query 'Capabilities' --output text
  aws cloudformation deploy --stack-name salud-animal-mexico-demo \
    --template-file infraestructura.json --capabilities CAPABILITY_IAM \
    --parameter-overrides "VpcId=$vpc" "SubnetId=$subnet" "KeyName=$key" "DemoCidr=$ip/32"
  aws cloudformation describe-stacks --stack-name salud-animal-mexico-demo --query 'Stacks[0].StackStatus' --output text
)
```

Esta operación crea los recursos facturables. El resultado esperado es `CREATE_COMPLETE`. CloudFormation conserva el bucket si la pila se elimina. La verificación SSH y la instalación del proyecto se hacen después de crear la pila.

### Laboratorio con permisos IAM limitados

Si el laboratorio no concede `iam:CreateRole`, usar el parámetro `ExistingInstanceProfile` con un perfil EC2 autorizado por el laboratorio. CloudFormation omite la creación del rol y del perfil en este caso. El operador debe poder pasar el rol a EC2 y el perfil debe poder leer los archivos de S3. Si una pila fallida conserva el bucket, verificar ubicación, bloqueo de acceso público, cifrado y versionado antes de usar su nombre en `ExistingWarehouseBucket`.

El primer intento del laboratorio quedó en `ROLLBACK_COMPLETE` por un rechazo de `iam:CreateRole`. Antes del reintento se debe confirmar el perfil autorizado y revisar los recursos retenidos.

## Almacén en S3

Antes de crear recursos, comprobar la identidad de AWS en PowerShell. Si todavía no hay una sesión local, iniciar sesión con las credenciales temporales de la consola.

```powershell
aws login --region us-east-1
aws sts get-caller-identity --region us-east-1 --query 'length(Account)' --output text
```

El resultado esperado del segundo comando es `12`. La consulta verifica la sesión sin mostrar el identificador de la cuenta. Cuando se usa IAM Identity Center, iniciar sesión con el perfil asignado mediante `aws sso login --profile NOMBRE_PERFIL` y usar ese perfil en la comprobación.

Habilitar bloqueo de acceso público, cifrado y versionado. El operador que publica necesita escritura sobre el prefijo de la versión. El rol de EC2 requiere `s3:GetObject` sobre `arn:aws:s3:::BUCKET/versiones/*`. EC2 recibe sus credenciales temporales a través del perfil de instancia.

El prefijo `versiones/<SHA>/` contiene subcarpetas `crudos`, `procesados` y `artefactos`. Incluye la cartografía original, tablas estatales y municipales, el mapa simplificado y el modelo con su evaluación. Los CSV de observaciones preservan periodo, fuente, alcance, unidad y especie. El historial federal contiene un registro por entidad y año. La tabla PostgreSQL `entidades_nacionales` guarda un registro por clave de entidad con sus indicadores y observaciones en JSON.

En PowerShell, con los artefactos del README generados y una identidad AWS autorizada para publicar:

```powershell
aws sts get-caller-identity
$Version = git rev-parse HEAD
.\.venv\Scripts\python.exe scripts/sincronizar_s3.py subir NOMBRE_BUCKET $Version
```

Publicar desde un commit limpio y conservar el SHA. Usar una versión nueva cuando cambien los datos o el modelo. Validar que la publicación terminó antes de desplegar esa versión.

## Instalación en Ubuntu

Tras autorizar y crear los recursos, conectar con `ssh -i RUTA_LLAVE ubuntu@IP_EC2`. Desde la sesión Ubuntu:

```bash
sudo apt update
sudo apt install -y git python3-venv postgresql nginx
sudo useradd --system --create-home --home-dir /var/lib/salud --shell /usr/sbin/nologin salud
sudo install -d -o salud -g salud /opt/salud-animal-mexico
sudo -u salud git clone https://github.com/Silverd51234324/salud-animal-mexico.git /opt/salud-animal-mexico
cd /opt/salud-animal-mexico
sudo -u salud git checkout --detach SHA_PUBLICADO
sudo -u salud python3 -m venv .venv
sudo -u salud .venv/bin/python -m pip install -r requirements.txt
sudo -u salud .venv/bin/python scripts/sincronizar_s3.py descargar NOMBRE_BUCKET SHA_PUBLICADO
sudo -u postgres createuser --pwprompt salud
sudo -u postgres createdb --owner=salud salud_animal_mexico
```

Crear `/etc/salud-animal-mexico/runtime.env` como root con permisos `0600`. Configurar `DATABASE_URL=postgresql+psycopg://salud:CLAVE_CODIFICADA@127.0.0.1:5432/salud_animal_mexico`. La contraseña se introduce en la sesión SSH y, si contiene caracteres reservados, se codifica para URL.

```bash
sudo install -m 0644 deploy/salud-{api,panel}.service /etc/systemd/system/
sudo install -m 0644 deploy/nginx.conf /etc/nginx/sites-available/salud
sudo unlink /etc/nginx/sites-enabled/default
sudo ln -s /etc/nginx/sites-available/salud /etc/nginx/sites-enabled/salud
sudo nginx -t
sudo systemctl daemon-reload
sudo systemctl enable --now postgresql salud-api salud-panel nginx
sudo systemctl reload nginx
```

## Evidencia tras el despliegue

Desde una máquina autorizada, verificar `http://IP_EC2/api/salud` con motor PostgreSQL, `/api/docs`, el mapa con 32 entidades y un recorrido con filtros y descarga de CSV. Comprobar que los puertos 8000, 8501 y 5432 quedan accesibles solo localmente. Reiniciar los servicios y repetir las comprobaciones. Guardar URL, SHA desplegado y resultados de verificación en la bitácora del proyecto.

Estado al 6 de diciembre de 2026. El operador confirmó `CREATE_COMPLETE` para `salud-animal-mexico-lab` en `us-east-1` tras reutilizar `LabInstanceProfile` y el bucket retenido. Siguen pendientes la conexión SSH, la carga real en S3, PostgreSQL remoto, la prueba externa y el reinicio de servicios.
