# 部署文档



## 环境

- Ubuntu 26.04 (WSL2)

- Python 3.14

- MySQL 8.4

- nginx 1.28



## 一、系统依赖

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip nginx mysql-server
sudo systemctl enable --now mysql nginx
```



## 二、数据库

```bash
sudo mysql -e "
CREATE DATABASE IF NOT EXISTS ledger DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'ledger'@'localhost' IDENTIFIED BY '123456';
GRANT ALL PRIVILEGES ON ledger.* TO 'ledger'@'localhost'
CREATE DATABASE IF NOT EXISTS ledger_test DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON ledger_test.* TO 'ledger'@'localhost';
FLUSH PRIVILEGES;"
```



## 三、代码与环境

```bash
sudo mkdir -p /home/eternal/projects && sudo chown eternal:eternal /home/eternal/projects
cd /home/eternal/projects
git clone <你的仓库> ledger        #或者 scp 上传
cd ledger

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```



## 四、配置

复制`.env.example`为`.env`，填写数据库连接

```
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=ledger
DB_PASSWORD=你的密码
DB_NAME=ledger
```

**systemd 用的环境文件** （不能带引号，权限600）：

```bash
grep -v '^#' .env | sed 's/"//g' | sudo tee /etc/ledger.env > /dev/null
sudo chmod 600 /etc/ledger.env
```



## 五、systemd

```bash
sudo cp deploy/ledger.service /etc/systemd/system
sudo systemctl daemon-reload
sudo systemctl enable --now ledger
sudo systemctl status ledger
```



## 六、nginx

```bash
sudo cp deploy/ledger.nginx /etc/nginx/sites-available/ledger
sudo ln -sf /etc/nginx/sites-available/ledger /etc/nginx/sites-enabled/ledger
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```



## 七、验证

```bash
curl -s http://127.0.0.1/records?limit=1
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1/docs
```



## 八、更新代码

```bash
cd /home/eternal/projects/ledger
git pull
source .venv/bin/activate && pip install -r requirements.txt
sudo systemctl restart ledger
```



## 九、排错

| 现象             | 检查                                                                                |
| -------------- | --------------------------------------------------------------------------------- |
| 502            | `systemctl status ledger`；`ss -ltnp \| grep 8000`；`tail /var/log/nginx/error.log` |
| 启动失败 200/CHDIR | `WorkingDirectory` 路径错（少个 `s` 也会报）                                                |
| 启动失败 203/EXEC  | `ExecStart` 必须是绝对路径                                                               |
| 连不上库           | `sudo cat /etc/ledger.env`（密码不能带引号）                                               |
| 看日志            | `journalctl -u ledger -f`；`tail -f /var/log/nginx/access.log`                     |
