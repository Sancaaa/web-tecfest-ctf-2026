/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.18-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: ctfd
-- ------------------------------------------------------
-- Server version	10.11.18-MariaDB-ubu2204

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `alembic_version`
--

DROP TABLE IF EXISTS `alembic_version`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `alembic_version`
--

LOCK TABLES `alembic_version` WRITE;
/*!40000 ALTER TABLE `alembic_version` DISABLE KEYS */;
INSERT INTO `alembic_version` VALUES
('48d8250d19bd');
/*!40000 ALTER TABLE `alembic_version` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `awards`
--

DROP TABLE IF EXISTS `awards`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `awards` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  `name` varchar(80) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  `value` int(11) DEFAULT NULL,
  `category` varchar(80) DEFAULT NULL,
  `icon` text DEFAULT NULL,
  `requirements` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`requirements`)),
  `type` varchar(80) DEFAULT 'standard',
  PRIMARY KEY (`id`),
  KEY `awards_ibfk_1` (`team_id`),
  KEY `awards_ibfk_2` (`user_id`),
  CONSTRAINT `awards_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `awards_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `awards`
--

LOCK TABLES `awards` WRITE;
/*!40000 ALTER TABLE `awards` DISABLE KEYS */;
/*!40000 ALTER TABLE `awards` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `brackets`
--

DROP TABLE IF EXISTS `brackets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `brackets` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `type` varchar(80) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `brackets`
--

LOCK TABLES `brackets` WRITE;
/*!40000 ALTER TABLE `brackets` DISABLE KEYS */;
/*!40000 ALTER TABLE `brackets` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `challenge_topics`
--

DROP TABLE IF EXISTS `challenge_topics`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `challenge_topics` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `challenge_id` int(11) DEFAULT NULL,
  `topic_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `challenge_id` (`challenge_id`),
  KEY `topic_id` (`topic_id`),
  CONSTRAINT `challenge_topics_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `challenge_topics_ibfk_2` FOREIGN KEY (`topic_id`) REFERENCES `topics` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `challenge_topics`
--

LOCK TABLES `challenge_topics` WRITE;
/*!40000 ALTER TABLE `challenge_topics` DISABLE KEYS */;
/*!40000 ALTER TABLE `challenge_topics` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `challenges`
--

DROP TABLE IF EXISTS `challenges`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `challenges` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(80) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `max_attempts` int(11) DEFAULT NULL,
  `value` int(11) DEFAULT NULL,
  `category` varchar(80) DEFAULT NULL,
  `type` varchar(80) DEFAULT NULL,
  `state` varchar(80) NOT NULL,
  `requirements` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`requirements`)),
  `connection_info` text DEFAULT NULL,
  `next_id` int(11) DEFAULT NULL,
  `attribution` text DEFAULT NULL,
  `logic` varchar(80) NOT NULL,
  `initial` int(11) DEFAULT NULL,
  `minimum` int(11) DEFAULT NULL,
  `decay` int(11) DEFAULT NULL,
  `function` varchar(32) DEFAULT NULL,
  `position` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `next_id` (`next_id`),
  CONSTRAINT `challenges_ibfk_1` FOREIGN KEY (`next_id`) REFERENCES `challenges` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `challenges`
--

LOCK TABLES `challenges` WRITE;
/*!40000 ALTER TABLE `challenges` DISABLE KEYS */;
INSERT INTO `challenges` VALUES
(1,'DEMO_demo-encoding','Did you know basic encoding? Need deleting spaces? howd?\n\n<div class=\"challenge-desc__illustration\"><img src=\"/themes/tecart/static/img/demo/howdy.png\" alt=\"Challenge Illustration\" class=\"challenge-illustration-img\"></div>',0,100,'CRYPTO','tecart','visible',NULL,NULL,NULL,'wondping0','any',NULL,NULL,NULL,'static',0),
(2,'DEMO_baby-rsa','Did you know basic encoding? Need deleting spaces? howd?\n\n<div class=\"challenge-desc__illustration\"><img src=\"/themes/tecart/static/img/demo/howdy.png\" alt=\"Challenge Illustration\" class=\"challenge-illustration-img\"></div>',0,200,'CRYPTO','tecart','visible',NULL,NULL,NULL,'wondping0','any',NULL,NULL,NULL,'static',0),
(3,'DEMO_lattice-form','Demo untuk uji tampilan tema. Aman dihapus.',0,350,'CRYPTO','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(4,'DEMO_elliptic-ordinal','Demo untuk uji tampilan tema. Aman dihapus.',0,500,'CRYPTO','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(5,'DEMO_multi-toolkit','Demo untuk uji tampilan tema. Aman dihapus.',0,100,'FORENSICS','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(6,'DEMO_lost-memory','Demo untuk uji tampilan tema. Aman dihapus.',0,250,'FORENSICS','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(7,'DEMO_canvas-sieve','Demo untuk uji tampilan tema. Aman dihapus.',0,300,'FORENSICS','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(8,'DEMO_ghost-in-log','Demo untuk uji tampilan tema. Aman dihapus.',0,450,'FORENSICS','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(9,'DEMO_generic-store-svc','Demo untuk uji tampilan tema. Aman dihapus.',0,150,'WEB','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(10,'DEMO_session-sj','Demo untuk uji tampilan tema. Aman dihapus.',0,250,'WEB','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(11,'DEMO_pharm-sort','Demo untuk uji tampilan tema. Aman dihapus.',0,400,'WEB','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(12,'DEMO_jwtme-just','Demo untuk uji tampilan tema. Aman dihapus.',0,500,'WEB','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(13,'DEMO_stack','Demo untuk uji tampilan tema. Aman dihapus.',0,200,'PWN','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(14,'DEMO_matrix','Demo untuk uji tampilan tema. Aman dihapus.',0,350,'PWN','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(15,'DEMO_undraw','Demo untuk uji tampilan tema. Aman dihapus.',0,450,'PWN','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(16,'DEMO_pwntools','Demo untuk uji tampilan tema. Aman dihapus.',0,600,'PWN','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(20,'DEMO_vault-crack','Dapatkah kamu membongkar logika verifikasi serial pada berkas binary sederhana ini?\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,100,'REV','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(21,'DEMO_asm-trace','Trace alur eksekusi assembly x86_64 untuk mengungkap rahasia yang tersembunyi.\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,250,'REV','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(22,'DEMO_packed-core','Binary ini diproteksi dengan custom packer. Unpack dan temukan rutinitas aslinya.\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,400,'REV','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(23,'DEMO_vm-obfuscator','Sebuah custom virtual machine sederhana mengaburkan instruksi kalkulasi flag.\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,500,'REV','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(24,'DEMO_sanity-check','Selamat datang di TecFest 2026! Salin flag berikut untuk memastikan koneksi Anda.\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,100,'MISC','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(25,'DEMO_pixel-stego','Ada pesan tersembunyi di lapisan warna gambar retro 8-bit ini.\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,200,'MISC','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(26,'DEMO_jail-escape','Sebuah lingkungan sandbox Python terbatas (pyjail). Bisakah kamu lolos dan membaca flag?\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,350,'MISC','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0),
(27,'DEMO_qr-puzzle','Susun kembali pecahan matriks QR code yang tersebar untuk membaca kontennya.\n\nDemo untuk uji tampilan tema. Aman dihapus.',0,450,'MISC','tecart','visible',NULL,NULL,NULL,NULL,'any',NULL,NULL,NULL,'static',0);
/*!40000 ALTER TABLE `challenges` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `comments`
--

DROP TABLE IF EXISTS `comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `comments` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` varchar(80) DEFAULT NULL,
  `content` text DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  `author_id` int(11) DEFAULT NULL,
  `challenge_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  `page_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `author_id` (`author_id`),
  KEY `challenge_id` (`challenge_id`),
  KEY `page_id` (`page_id`),
  KEY `team_id` (`team_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `comments_ibfk_1` FOREIGN KEY (`author_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `comments_ibfk_2` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `comments_ibfk_3` FOREIGN KEY (`page_id`) REFERENCES `pages` (`id`) ON DELETE CASCADE,
  CONSTRAINT `comments_ibfk_4` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `comments_ibfk_5` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `comments`
--

LOCK TABLES `comments` WRITE;
/*!40000 ALTER TABLE `comments` DISABLE KEYS */;
/*!40000 ALTER TABLE `comments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `config`
--

DROP TABLE IF EXISTS `config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `config` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `key` text DEFAULT NULL,
  `value` text DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `config`
--

LOCK TABLES `config` WRITE;
/*!40000 ALTER TABLE `config` DISABLE KEYS */;
INSERT INTO `config` VALUES
(1,'ctf_version','3.8.8'),
(2,'dynamic_challenges_alembic_version','93284ed9c099'),
(3,'ctf_name','TecFest CyberSecurity'),
(4,'ctf_description','Cyber Security Competition'),
(5,'user_mode','teams'),
(6,'ctf_theme','tecart'),
(7,'start',NULL),
(8,'end',NULL),
(9,'freeze',NULL),
(10,'challenge_visibility','private'),
(11,'registration_visibility','public'),
(12,'score_visibility','public'),
(13,'account_visibility','public'),
(14,'verify_emails',NULL),
(15,'social_shares',NULL),
(16,'team_size',NULL),
(17,'mail_server',NULL),
(18,'mail_port',NULL),
(19,'mail_tls',NULL),
(20,'mail_ssl',NULL),
(21,'mail_username',NULL),
(22,'mail_password',NULL),
(23,'mail_useauth',NULL),
(24,'setup','1'),
(25,'version_latest','https://github.com/CTFd/CTFd/releases/tag/3.8.9'),
(26,'next_update_check','1792972914'),
(27,'ctf_logo','/themes/tecart/static/img/logo.svg'),
(28,'ctf_small_icon','/themes/tecart/static/img/favicon.png'),
(29,'server_sent_events','0');
/*!40000 ALTER TABLE `config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dynamic_challenge`
--

DROP TABLE IF EXISTS `dynamic_challenge`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `dynamic_challenge` (
  `id` int(11) NOT NULL,
  `dynamic_initial` int(11) DEFAULT NULL,
  `dynamic_minimum` int(11) DEFAULT NULL,
  `dynamic_decay` int(11) DEFAULT NULL,
  `dynamic_function` varchar(32) DEFAULT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `dynamic_challenge_ibfk_1` FOREIGN KEY (`id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dynamic_challenge`
--

LOCK TABLES `dynamic_challenge` WRITE;
/*!40000 ALTER TABLE `dynamic_challenge` DISABLE KEYS */;
/*!40000 ALTER TABLE `dynamic_challenge` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `field_entries`
--

DROP TABLE IF EXISTS `field_entries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `field_entries` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` varchar(80) DEFAULT NULL,
  `value` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`value`)),
  `field_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `field_id` (`field_id`),
  KEY `team_id` (`team_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `field_entries_ibfk_1` FOREIGN KEY (`field_id`) REFERENCES `fields` (`id`) ON DELETE CASCADE,
  CONSTRAINT `field_entries_ibfk_2` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `field_entries_ibfk_3` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `field_entries`
--

LOCK TABLES `field_entries` WRITE;
/*!40000 ALTER TABLE `field_entries` DISABLE KEYS */;
/*!40000 ALTER TABLE `field_entries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fields`
--

DROP TABLE IF EXISTS `fields`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `fields` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` text DEFAULT NULL,
  `type` varchar(80) DEFAULT NULL,
  `field_type` varchar(80) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `required` tinyint(1) DEFAULT NULL,
  `public` tinyint(1) DEFAULT NULL,
  `editable` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fields`
--

LOCK TABLES `fields` WRITE;
/*!40000 ALTER TABLE `fields` DISABLE KEYS */;
/*!40000 ALTER TABLE `fields` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `files`
--

DROP TABLE IF EXISTS `files`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `files` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` varchar(80) DEFAULT NULL,
  `location` text DEFAULT NULL,
  `challenge_id` int(11) DEFAULT NULL,
  `page_id` int(11) DEFAULT NULL,
  `sha1sum` varchar(40) DEFAULT NULL,
  `solution_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `page_id` (`page_id`),
  KEY `files_ibfk_1` (`challenge_id`),
  KEY `solution_id` (`solution_id`),
  CONSTRAINT `files_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `files_ibfk_2` FOREIGN KEY (`page_id`) REFERENCES `pages` (`id`),
  CONSTRAINT `files_ibfk_3` FOREIGN KEY (`solution_id`) REFERENCES `solutions` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `files`
--

LOCK TABLES `files` WRITE;
/*!40000 ALTER TABLE `files` DISABLE KEYS */;
INSERT INTO `files` VALUES
(1,'challenge','e567c28a14614b94c16e563b05894b27/cipher.txt',1,NULL,'22596363b3de40b06f981fb85d82312e8c0ed511',NULL),
(2,'challenge','587ad432ce030185ff5b5e136f8a16bf/cipher.txt',2,NULL,'22596363b3de40b06f981fb85d82312e8c0ed511',NULL);
/*!40000 ALTER TABLE `files` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `flags`
--

DROP TABLE IF EXISTS `flags`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `flags` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `challenge_id` int(11) DEFAULT NULL,
  `type` varchar(80) DEFAULT NULL,
  `content` text DEFAULT NULL,
  `data` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `flags_ibfk_1` (`challenge_id`),
  CONSTRAINT `flags_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `flags`
--

LOCK TABLES `flags` WRITE;
/*!40000 ALTER TABLE `flags` DISABLE KEYS */;
INSERT INTO `flags` VALUES
(4,1,'static','TECFEST{d3m0_fl4g_f0r_t3st1ng}',NULL),
(5,2,'static','TECFEST{b4by_rs4_s0lv3d_succ3ssfully}',NULL),
(6,20,'static','TECFEST{d3m0_r3v_v4ult_cr4ck3d}',NULL),
(7,21,'static','TECFEST{d3m0_r3v_4sm_tr4c3_s0lv3d}',NULL),
(8,22,'static','TECFEST{d3m0_r3v_p4ck3d_c0r3_pwned}',NULL),
(9,23,'static','TECFEST{d3m0_r3v_vm_d30bfusc4t3d}',NULL),
(10,24,'static','TECFEST{w3lc0m3_t0_t3cf3st_2026_m1sc}',NULL),
(11,25,'static','TECFEST{d3m0_m1sc_p1x3l_st3g4n0}',NULL),
(12,26,'static','TECFEST{d3m0_m1sc_pyj41l_3sc4p3d}',NULL),
(13,27,'static','TECFEST{d3m0_m1sc_qr_m4tr1x_c0mpl3t3}',NULL),
(14,3,'static','TECFEST{l4tt1c3_f0rm_cr4ck3d}',NULL),
(15,4,'static','TECFEST{3ll1pt1c_0rd1n4l_s0lv3d}',NULL),
(16,5,'static','TECFEST{mult1_t00lk1t_f0r3ns1cs}',NULL),
(17,6,'static','TECFEST{l0st_m3m0ry_dump_4n4lyz3d}',NULL),
(18,7,'static','TECFEST{c4nv4s_s13v3_p1x3l_r3v34l}',NULL),
(19,8,'static','TECFEST{gh0st_1n_th3_l0g_tr4c3d}',NULL),
(20,9,'static','TECFEST{g3n3r1c_st0r3_1dj0r_pwn}',NULL),
(21,10,'static','TECFEST{s3ss10n_f1x4t10n_byp4ss}',NULL),
(22,11,'static','TECFEST{sqli_0rd3r_by_3xpl01t3d}',NULL),
(23,12,'static','TECFEST{jwt_n0n3_4lg0r1thm_h4ck}',NULL),
(24,13,'static','TECFEST{st4ck_0v3rfl0w_b4s1c_r0p}',NULL),
(25,14,'static','TECFEST{m4tr1x_f0rm4t_str1ng_pwn}',NULL),
(26,15,'static','TECFEST{undr4w_us3_4ft3r_fr33}',NULL),
(27,16,'static','TECFEST{pwnt00ls_r3t2l1bc_m4st3r}',NULL);
/*!40000 ALTER TABLE `flags` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `hints`
--

DROP TABLE IF EXISTS `hints`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `hints` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` varchar(80) DEFAULT NULL,
  `challenge_id` int(11) DEFAULT NULL,
  `content` text DEFAULT NULL,
  `cost` int(11) DEFAULT NULL,
  `requirements` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`requirements`)),
  `title` varchar(80) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `hints_ibfk_1` (`challenge_id`),
  CONSTRAINT `hints_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `hints`
--

LOCK TABLES `hints` WRITE;
/*!40000 ALTER TABLE `hints` DISABLE KEYS */;
/*!40000 ALTER TABLE `hints` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` text DEFAULT NULL,
  `content` text DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `team_id` (`team_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`),
  CONSTRAINT `notifications_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES
(1,'Selamat Datang di TecFest CyberSecurity 2026!','<p>Selamat datang para pejuang cyber di <strong>TecFest CyberSecurity 2026</strong>! Kompetisi resmi dibuka. Jelajahi tantangan dari berbagai kategori: <em>Web Exploitation, Cryptography, Reverse Engineering, Pwnable, Digital Forensics,</em> dan <em>Miscellaneous</em>.</p><p>Kumpulkan bendera (flags) sebanyak mungkin dan raih posisi teratas di <strong>Scoreboard</strong>. Selamat bertanding dan <em>Happy Hacking</em>!</p>','2026-10-25 18:00:00.000000',NULL,NULL),
(2,'Petunjuk Tambahan (Hint) Kategori Web & Forensics Dirilis','<p>Panitia telah merilis hint tambahan untuk beberapa challenge. Peserta dapat melihat petunjuk ini langsung pada modal detail challenge masing-masing tanpa pengurangan poin.</p>','2026-10-25 19:30:00.000000',NULL,NULL),
(3,'Pengingat: Aturan Flag Sharing & Freeze Time Scoreboard','<p>Dilarang keras melakukan sharing flag atau serangan DDoS pada infrastruktur platform. Papan skor (Scoreboard) akan mengalami <strong>Freeze Time</strong> 1 jam sebelum kompetisi berakhir untuk babak final.</p>','2026-10-25 20:45:00.000000',NULL,NULL),
(4,'Fitur Baru: Musik Chiptune & Mode Gelap (Dark Mode)','<p>Kamu sekarang dapat menikmati musik 8-bit chiptune retro melalui tombol audio di navbar, serta beralih antara <strong>Mode Siang</strong> dan <strong>Mode Malam</strong> sesuai kenyamanan mata.</p>','2026-10-25 21:50:00.000000',NULL,NULL);
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pages`
--

DROP TABLE IF EXISTS `pages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `pages` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(80) DEFAULT NULL,
  `route` varchar(128) DEFAULT NULL,
  `content` text DEFAULT NULL,
  `draft` tinyint(1) DEFAULT NULL,
  `hidden` tinyint(1) DEFAULT NULL,
  `auth_required` tinyint(1) DEFAULT NULL,
  `format` varchar(80) DEFAULT NULL,
  `link_target` varchar(80) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `route` (`route`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pages`
--

LOCK TABLES `pages` WRITE;
/*!40000 ALTER TABLE `pages` DISABLE KEYS */;
INSERT INTO `pages` VALUES
(1,'TecFest CyberSecurity','index','Kompetisi keamanan siber oleh TecArtLab, Divisi Keamanan Siber,\nUKM-KS Universitas Udayana.\n',0,NULL,NULL,'markdown',NULL),
(2,'Peraturan Kompetisi','rules','Aturan ini berlaku untuk seluruh peserta TECART CTF. Dengan mengikuti\nkompetisi, setiap tim dianggap telah membaca dan menyetujui isinya.\n\n## Peserta dan Tim\n\n- Peserta adalah pelajar/mahasiswa yang terdaftar pada TecFest.\n- Setiap tim berisi **3 orang**. Susunan anggota tidak dapat diubah setelah\n  kompetisi dimulai.\n- **Kredensial akun diberikan oleh panitia.** Peserta tidak mendaftar sendiri\n  melalui situs; gunakan email dan kata sandi yang kalian terima.\n- Satu akun mewakili satu tim. Berbagi akun dengan tim lain tidak diizinkan.\n\n## Kategori Challenge\n\nChallenge dibagi ke dalam beberapa kategori: **Web, Crypto, Forensics,\nPwn, Reverse Engineering,** dan **Misc**. Setiap challenge bernilai poin\nsesuai tingkat kesulitannya.\n\n## Format Flag\n\nJawaban setiap challenge berupa flag dengan format `tecart{flag}`.\nFlag bersifat **case-sensitive** — perhatikan huruf besar dan kecilnya.\nSalin apa adanya, jangan menambahkan spasi di awal atau akhir.\n\n## Cara Mengumpulkan\n\n1. Buka halaman **Challenges** dan pilih challenge yang ingin dikerjakan.\n2. Kerjakan challenge tersebut, lalu temukan flag-nya.\n3. Isi kolom **AI Source** dengan tautan sumber atau referensi yang kalian\n   gunakan (boleh tautan dokumentasi, artikel, atau repositori).\n4. Unggah berkas **Solver / Script** yang kalian pakai untuk menyelesaikan\n   challenge.\n5. Kirim flag kalian.\n\nField **AI Source** dan **Solver / Script** wajib diisi. Panitia memeriksa\nkeduanya secara manual setelah kompetisi berakhir. Pengumpulan yang tidak\nlengkap tetap mendapat poin, tetapi dapat ditinjau ulang oleh panitia.\n\n## Yang Dilarang\n\n- Menyerang infrastruktur penyelenggara, termasuk situs CTF, server penilaian,\n  jaringan, dan layanan pendukung lainnya.\n- Menyerang akun, perangkat, atau challenge milik peserta lain.\n- Membagikan flag, jawaban, atau solusi kepada tim lain dengan cara apa pun.\n- Melakukan _brute force_, pemindaian massal, atau serangan otomatis terhadap\n  platform lomba.\n- Mencoba mengakses, mengubah, atau menghapus data milik tim lain.\n- Menggunakan celah pada platform lomba untuk mendapatkan poin.\n- Mencoba mengeksploitasi sistem penilaian atau memalsukan pengumpulan.\n\nSeluruh aktivitas hanya boleh diarahkan pada challenge yang disediakan.\nLingkup penyerangan dibatasi ketat pada target di dalam challenge tersebut.\n\n## Poin dan Papan Skor\n\n- Poin diberikan saat flag dikirim dengan benar untuk pertama kalinya.\n- Pengiriman berulang untuk challenge yang sama tidak menambah poin.\n- Papan skor akan **dibekukan** menjelang akhir kompetisi. Setelah waktu\n  pembekuan, penyelesaian challenge tetap tercatat, tetapi tidak lagi\n  memengaruhi urutan papan skor sampai kompetisi berakhir.\n- Keputusan panitia mengenai penilaian bersifat final.\n\n## Sanksi\n\nPanitia berhak memberikan peringatan, mengurangi poin, atau\n**mendiskualifikasi** tim yang melanggar aturan di atas. Diskualifikasi\nberarti seluruh poin tim dihapus dan tim tersebut tidak diikutsertakan dalam\npenilaian akhir.\n\n## Pelaporan\n\nJika kalian menemukan masalah teknis, bug pada challenge, atau melihat\npelanggaran oleh tim lain, laporkan segera kepada panitia melalui kanal\nkontak resmi. Jangan menyelesaikan masalah tersebut sendiri.\n',0,1,0,'markdown',NULL),
(3,'Tentang TECART','about','## Memahami TECART\n\nTECART adalah kompetisi keamanan siber yang dirancang untuk menguji\nkemampuan peserta dalam menemukan, menganalisis, dan mengeksploitasi\nkerentanan secara etis. Bergabunglah dan buktikan kemampuanmu!\n\nHadapi berbagai tantangan keamanan siber dan buktikan kemampuanmu dalam\nmenemukan celah, menganalisis sistem, dan menyelesaikan challenge dari\nberbagai kategori: Web, Crypto, Forensics, Pwn, dan lainnya.\n\n## Apa Itu Capture The Flag\n\nCapture The Flag (CTF) adalah bentuk kompetisi keamanan siber tempat peserta\nberlomba menemukan \"flag\" — potongan teks rahasia — yang disembunyikan di\ndalam sistem, berkas, atau program buatan. Setiap flag yang berhasil\nditemukan bernilai poin, dan tim dengan poin terbanyak memenangkan kompetisi.\n\nCTF melatih cara berpikir yang sama dengan yang dipakai seorang praktisi\nkeamanan: membaca kode, memahami alur sistem, menemukan asumsi yang keliru,\ndan menyusun langkah eksploitasi yang tepat.\n\n## Kategori Lomba\n\n- **Web** — kerentanan pada aplikasi berbasis web.\n- **Crypto** — kriptografi dan pemecahan sandi.\n- **Forensics** — analisis barang bukti digital dan pemulihan data.\n- **Pwn** — eksploitasi tingkat rendah dan penyusunan payload.\n- **Reverse Engineering** — membongkar cara kerja program dari berkasnya.\n- **Misc** — tantangan lain yang tidak masuk kategori di atas.\n\n## Penyelenggara\n\nTECART diselenggarakan oleh **TecArtLab, Divisi Keamanan Siber**, Unit\nKegiatan Mahasiswa Karya Salemba Empat (UKM-KS) Universitas Udayana, sebagai\nbagian dari rangkaian acara **TecFest**.\n\n## Cara Mengikuti\n\nKredensial akun tim diberikan langsung oleh panitia kepada setiap tim yang\nterdaftar. Setelah menerima kredensial, masuk ke situs ini menggunakan email\nyang terdaftar, lalu mulai kerjakan challenge dari halaman Challenges.\n\nAturan lengkap kompetisi dapat dibaca pada halaman **Peraturan Kompetisi**.\n',0,1,0,'markdown',NULL),
(4,'Kontak','contact','Ada pertanyaan, kendala teknis, atau sesuatu yang perlu dilaporkan? Hubungi\npanitia melalui kanal resmi di bawah ini.\n\n## Kanal Resmi\n\n| Keperluan | Kanal |\n|---|---|\n| Pertanyaan umum | [EMAIL PANITIA] |\n| Kendala teknis saat lomba | [EMAIL TEKNIS PANITIA] |\n| Laporan pelanggaran | [EMAIL PANITIA] |\n| Informasi cepat | [AKUN INSTAGRAM TECART] |\n| Diskusi dan pengumuman | [GRUP WHATSAPP / DISCORD PANITIA] |\n\nSeluruh detail kontak di atas masih berupa placeholder dan akan diisi oleh\npanitia sebelum kompetisi dimulai.\n\n## Sebelum Menghubungi\n\nSupaya penanganan lebih cepat, periksa dulu hal berikut:\n\n- Pastikan kalian sudah masuk menggunakan email yang terdaftar. Sebagian\n  besar kendala tampilan berasal dari sesi yang belum masuk.\n- Coba muat ulang halaman, atau keluar lalu masuk kembali.\n- Pastikan koneksi internet kalian stabil.\n\n## Saat Melapor\n\nSertakan informasi berikut agar panitia dapat menelusuri masalahnya:\n\n- Nama tim dan email yang terdaftar.\n- Halaman atau challenge yang bermasalah.\n- Waktu kejadian.\n- Tangkapan layar, pesan galat, atau langkah yang kalian lakukan sebelum\n  masalah muncul.\n\n## Waktu Layanan\n\nPanitia melayani pertanyaan pada jam kerja selama periode kompetisi.\nLaporan yang masuk menjelang penutupan akan tetap dicatat, tetapi\npenyelesaiannya dapat berlanjut setelah kompetisi berakhir.\n\n## Kanal Tidak Resmi\n\nPanitia **tidak** menghubungi peserta melalui akun pribadi, dan tidak pernah\nmeminta kata sandi, kode aktivasi, atau data pribadi melalui pesan langsung.\nAbaikan dan laporkan setiap permintaan semacam itu.\n',0,1,0,'markdown',NULL),
(5,'Kebijakan Privasi','privacy-policy','Kebijakan ini menjelaskan data apa saja yang dikumpulkan TECART CTF, untuk\napa data itu dipakai, dan bagaimana peserta dapat meminta penghapusannya.\n\n## Data yang Dikumpulkan\n\n- **Data akun** — nama tim, nama anggota, dan alamat email yang terdaftar.\n- **Data institusi** — asal sekolah atau kampus, bila dicantumkan saat\n  pendaftaran.\n- **Data kompetisi** — waktu pengiriman flag, status benar atau salah, dan\n  poin yang diperoleh.\n- **Berkas unggahan** — berkas Solver / Script yang kalian kirimkan bersama\n  flag.\n- **Tautan AI Source** — tautan referensi yang kalian cantumkan pada saat\n  mengirim flag.\n\nKami tidak mengumpulkan kata sandi dalam bentuk yang dapat dibaca, dan tidak\nmelacak aktivitas kalian di luar situs kompetisi.\n\n## Penggunaan Data\n\nData di atas dipakai untuk:\n\n- menjalankan kompetisi dan menghitung poin;\n- menampilkan papan skor dan hasil akhir;\n- memeriksa pengumpulan Solver / Script sesuai peraturan lomba;\n- menghubungi peserta mengenai hal-hal teknis selama kompetisi berlangsung;\n- menyusun laporan penyelenggaraan acara dalam bentuk agregat.\n\nPapan skor menampilkan nama tim. Pastikan nama tim tidak memuat data pribadi\nyang tidak ingin kalian tampilkan secara publik.\n\n## Berbagi Data\n\nKami **tidak menjual** dan tidak menyewakan data peserta kepada pihak ketiga.\nData hanya dapat dibuka oleh panitia TECART yang membutuhkannya untuk\nmenjalankan kompetisi.\n\nData akan diungkapkan kepada pihak luar hanya bila diwajibkan oleh hukum yang\nberlaku, atau atas permintaan resmi dari instansi yang berwenang.\n\n## Penyimpanan\n\nData kompetisi disimpan selama masa penyelenggaraan dan masa pelaporan\nkegiatan. Setelah itu data dihapus atau dianonimkan sehingga tidak lagi dapat\ndihubungkan dengan peserta tertentu.\n\nBerkas Solver / Script disimpan lebih singkat, yaitu sampai proses pemeriksaan\noleh panitia selesai.\n\n## Hak Peserta\n\nKalian dapat meminta hal berikut dengan menghubungi panitia melalui halaman\n**Kontak**:\n\n- melihat data apa saja yang tersimpan tentang tim kalian;\n- memperbaiki data yang tidak akurat;\n- meminta penghapusan data kalian.\n\nPermintaan akan diproses setelah kompetisi berakhir, karena data tersebut\nmasih dibutuhkan untuk menjalankan dan menilai lomba.\n\n## Perubahan Kebijakan\n\nKebijakan ini dapat diperbarui bila ada perubahan pada penyelenggaraan acara.\nVersi terbaru akan selalu ditampilkan pada halaman ini.\n',0,1,0,'markdown',NULL);
/*!40000 ALTER TABLE `pages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ratings`
--

DROP TABLE IF EXISTS `ratings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `ratings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `challenge_id` int(11) DEFAULT NULL,
  `value` int(11) DEFAULT NULL,
  `review` varchar(2000) DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`,`challenge_id`),
  KEY `challenge_id` (`challenge_id`),
  CONSTRAINT `ratings_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `ratings_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ratings`
--

LOCK TABLES `ratings` WRITE;
/*!40000 ALTER TABLE `ratings` DISABLE KEYS */;
/*!40000 ALTER TABLE `ratings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `solutions`
--

DROP TABLE IF EXISTS `solutions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `solutions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `challenge_id` int(11) DEFAULT NULL,
  `content` text DEFAULT NULL,
  `state` varchar(80) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `challenge_id` (`challenge_id`),
  CONSTRAINT `solutions_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `solutions`
--

LOCK TABLES `solutions` WRITE;
/*!40000 ALTER TABLE `solutions` DISABLE KEYS */;
/*!40000 ALTER TABLE `solutions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `solves`
--

DROP TABLE IF EXISTS `solves`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `solves` (
  `id` int(11) NOT NULL,
  `challenge_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `challenge_id` (`challenge_id`,`team_id`),
  UNIQUE KEY `challenge_id_2` (`challenge_id`,`user_id`),
  KEY `team_id` (`team_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `solves_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `solves_ibfk_2` FOREIGN KEY (`id`) REFERENCES `submissions` (`id`) ON DELETE CASCADE,
  CONSTRAINT `solves_ibfk_3` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `solves_ibfk_4` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `solves`
--

LOCK TABLES `solves` WRITE;
/*!40000 ALTER TABLE `solves` DISABLE KEYS */;
INSERT INTO `solves` VALUES
(1,11,NULL,1),
(2,3,NULL,1),
(3,7,NULL,1),
(4,16,NULL,1),
(5,1,NULL,1),
(6,2,NULL,1),
(7,9,NULL,1),
(8,13,NULL,1),
(9,6,NULL,1),
(10,5,NULL,1),
(11,12,NULL,1),
(12,14,NULL,1),
(13,10,NULL,1),
(14,8,NULL,1),
(15,15,NULL,1),
(16,4,NULL,1),
(17,14,NULL,2),
(18,2,NULL,2),
(19,4,NULL,2),
(20,15,NULL,2),
(21,9,NULL,2),
(22,7,NULL,2),
(23,1,NULL,2),
(24,13,NULL,2),
(25,16,NULL,2),
(26,6,NULL,2),
(27,11,NULL,2),
(28,5,NULL,2),
(29,10,NULL,2),
(30,3,NULL,2),
(31,13,NULL,3),
(32,1,NULL,3),
(33,4,NULL,3),
(34,15,NULL,3),
(35,9,NULL,3),
(36,3,NULL,3),
(37,5,NULL,3),
(38,7,NULL,3),
(39,11,NULL,3),
(40,10,NULL,3),
(41,16,NULL,3),
(42,12,NULL,3),
(43,10,NULL,4),
(44,9,NULL,4),
(45,14,NULL,4),
(46,11,NULL,4),
(47,3,NULL,4),
(48,2,NULL,4),
(49,16,NULL,4),
(50,4,NULL,4),
(51,6,NULL,4),
(52,1,NULL,4),
(53,5,NULL,4),
(54,3,NULL,5),
(55,10,NULL,5),
(56,1,NULL,5),
(57,15,NULL,5),
(58,4,NULL,5),
(59,8,NULL,5),
(60,9,NULL,5),
(61,7,NULL,5),
(62,6,NULL,5),
(63,15,NULL,6),
(64,10,NULL,6),
(65,8,NULL,6),
(66,6,NULL,6),
(67,5,NULL,6),
(68,4,NULL,6),
(69,3,NULL,6),
(70,11,NULL,6),
(71,2,NULL,6),
(72,10,NULL,7),
(73,9,NULL,7),
(74,8,NULL,7),
(75,6,NULL,7),
(76,12,NULL,7),
(77,14,NULL,7),
(78,5,NULL,7),
(79,3,NULL,8),
(80,2,NULL,8),
(81,9,NULL,8),
(82,7,NULL,8),
(83,16,NULL,8),
(84,6,NULL,8),
(85,5,NULL,9),
(86,15,NULL,9),
(87,8,NULL,9),
(88,7,NULL,9),
(89,1,NULL,9),
(90,3,NULL,10),
(91,13,NULL,10),
(92,9,NULL,10),
(93,10,NULL,10),
(94,11,NULL,11),
(95,6,NULL,11),
(96,12,NULL,11),
(97,12,NULL,12),
(98,10,NULL,12),
(99,16,NULL,13),
(100,15,NULL,14);
/*!40000 ALTER TABLE `solves` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `submissions`
--

DROP TABLE IF EXISTS `submissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `submissions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `challenge_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  `ip` varchar(46) DEFAULT NULL,
  `provided` text DEFAULT NULL,
  `type` varchar(32) DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `challenge_id` (`challenge_id`),
  KEY `team_id` (`team_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `submissions_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `submissions_ibfk_2` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `submissions_ibfk_3` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=108 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `submissions`
--

LOCK TABLES `submissions` WRITE;
/*!40000 ALTER TABLE `submissions` DISABLE KEYS */;
INSERT INTO `submissions` VALUES
(1,11,NULL,1,'10.0.0.1','DEMO{01_11}','correct','2026-10-06 13:17:58.063975'),
(2,3,NULL,1,'10.0.0.1','DEMO{01_3}','correct','2026-10-06 13:17:58.066023'),
(3,7,NULL,1,'10.0.0.1','DEMO{01_7}','correct','2026-10-06 13:17:58.071401'),
(4,16,NULL,1,'10.0.0.1','DEMO{01_16}','correct','2026-10-06 13:17:58.075802'),
(5,1,NULL,1,'10.0.0.1','DEMO{01_1}','correct','2026-10-06 13:17:58.077093'),
(6,2,NULL,1,'10.0.0.1','DEMO{01_2}','correct','2026-10-06 13:17:58.078223'),
(7,9,NULL,1,'10.0.0.1','DEMO{01_9}','correct','2026-10-06 13:17:58.079433'),
(8,13,NULL,1,'10.0.0.1','DEMO{01_13}','correct','2026-10-06 13:17:58.080561'),
(9,6,NULL,1,'10.0.0.1','DEMO{01_6}','correct','2026-10-06 13:17:58.081814'),
(10,5,NULL,1,'10.0.0.1','DEMO{01_5}','correct','2026-10-06 13:17:58.082975'),
(11,12,NULL,1,'10.0.0.1','DEMO{01_12}','correct','2026-10-06 13:17:58.084095'),
(12,14,NULL,1,'10.0.0.1','DEMO{01_14}','correct','2026-10-06 13:17:58.085219'),
(13,10,NULL,1,'10.0.0.1','DEMO{01_10}','correct','2026-10-06 13:17:58.086346'),
(14,8,NULL,1,'10.0.0.1','DEMO{01_8}','correct','2026-10-06 13:17:58.087480'),
(15,15,NULL,1,'10.0.0.1','DEMO{01_15}','correct','2026-10-06 13:17:58.088603'),
(16,4,NULL,1,'10.0.0.1','DEMO{01_4}','correct','2026-10-06 13:17:58.089739'),
(17,14,NULL,2,'10.0.0.2','DEMO{02_14}','correct','2026-10-06 13:17:58.091023'),
(18,2,NULL,2,'10.0.0.2','DEMO{02_2}','correct','2026-10-06 13:17:58.092173'),
(19,4,NULL,2,'10.0.0.2','DEMO{02_4}','correct','2026-10-06 13:17:58.093290'),
(20,15,NULL,2,'10.0.0.2','DEMO{02_15}','correct','2026-10-06 13:17:58.094395'),
(21,9,NULL,2,'10.0.0.2','DEMO{02_9}','correct','2026-10-06 13:17:58.095670'),
(22,7,NULL,2,'10.0.0.2','DEMO{02_7}','correct','2026-10-06 13:17:58.096810'),
(23,1,NULL,2,'10.0.0.2','DEMO{02_1}','correct','2026-10-06 13:17:58.097944'),
(24,13,NULL,2,'10.0.0.2','DEMO{02_13}','correct','2026-10-06 13:17:58.099133'),
(25,16,NULL,2,'10.0.0.2','DEMO{02_16}','correct','2026-10-06 13:17:58.100257'),
(26,6,NULL,2,'10.0.0.2','DEMO{02_6}','correct','2026-10-06 13:17:58.101381'),
(27,11,NULL,2,'10.0.0.2','DEMO{02_11}','correct','2026-10-06 13:17:58.102507'),
(28,5,NULL,2,'10.0.0.2','DEMO{02_5}','correct','2026-10-06 13:17:58.103682'),
(29,10,NULL,2,'10.0.0.2','DEMO{02_10}','correct','2026-10-06 13:17:58.104804'),
(30,3,NULL,2,'10.0.0.2','DEMO{02_3}','correct','2026-10-06 13:17:58.105933'),
(31,13,NULL,3,'10.0.0.3','DEMO{03_13}','correct','2026-10-06 13:17:58.107314'),
(32,1,NULL,3,'10.0.0.3','DEMO{03_1}','correct','2026-10-06 13:17:58.108466'),
(33,4,NULL,3,'10.0.0.3','DEMO{03_4}','correct','2026-10-06 13:17:58.109634'),
(34,15,NULL,3,'10.0.0.3','DEMO{03_15}','correct','2026-10-06 13:17:58.110804'),
(35,9,NULL,3,'10.0.0.3','DEMO{03_9}','correct','2026-10-06 13:17:58.111947'),
(36,3,NULL,3,'10.0.0.3','DEMO{03_3}','correct','2026-10-06 13:17:58.113067'),
(37,5,NULL,3,'10.0.0.3','DEMO{03_5}','correct','2026-10-06 13:17:58.114305'),
(38,7,NULL,3,'10.0.0.3','DEMO{03_7}','correct','2026-10-06 13:17:58.115480'),
(39,11,NULL,3,'10.0.0.3','DEMO{03_11}','correct','2026-10-06 13:17:58.116606'),
(40,10,NULL,3,'10.0.0.3','DEMO{03_10}','correct','2026-10-06 13:17:58.117734'),
(41,16,NULL,3,'10.0.0.3','DEMO{03_16}','correct','2026-10-06 13:17:58.118917'),
(42,12,NULL,3,'10.0.0.3','DEMO{03_12}','correct','2026-10-06 13:17:58.120583'),
(43,10,NULL,4,'10.0.0.4','DEMO{04_10}','correct','2026-10-06 13:17:58.122108'),
(44,9,NULL,4,'10.0.0.4','DEMO{04_9}','correct','2026-10-06 13:17:58.123910'),
(45,14,NULL,4,'10.0.0.4','DEMO{04_14}','correct','2026-10-06 13:17:58.125133'),
(46,11,NULL,4,'10.0.0.4','DEMO{04_11}','correct','2026-10-06 13:17:58.126290'),
(47,3,NULL,4,'10.0.0.4','DEMO{04_3}','correct','2026-10-06 13:17:58.127428'),
(48,2,NULL,4,'10.0.0.4','DEMO{04_2}','correct','2026-10-06 13:17:58.128547'),
(49,16,NULL,4,'10.0.0.4','DEMO{04_16}','correct','2026-10-06 13:17:58.129740'),
(50,4,NULL,4,'10.0.0.4','DEMO{04_4}','correct','2026-10-06 13:17:58.130902'),
(51,6,NULL,4,'10.0.0.4','DEMO{04_6}','correct','2026-10-06 13:17:58.132034'),
(52,1,NULL,4,'10.0.0.4','DEMO{04_1}','correct','2026-10-06 13:17:58.133151'),
(53,5,NULL,4,'10.0.0.4','DEMO{04_5}','correct','2026-10-06 13:17:58.134290'),
(54,3,NULL,5,'10.0.0.5','DEMO{05_3}','correct','2026-10-06 13:17:58.135456'),
(55,10,NULL,5,'10.0.0.5','DEMO{05_10}','correct','2026-10-06 13:17:58.136598'),
(56,1,NULL,5,'10.0.0.5','DEMO{05_1}','correct','2026-10-06 13:17:58.137711'),
(57,15,NULL,5,'10.0.0.5','DEMO{05_15}','correct','2026-10-06 13:17:58.139571'),
(58,4,NULL,5,'10.0.0.5','DEMO{05_4}','correct','2026-10-06 13:17:58.141301'),
(59,8,NULL,5,'10.0.0.5','DEMO{05_8}','correct','2026-10-06 13:17:58.142894'),
(60,9,NULL,5,'10.0.0.5','DEMO{05_9}','correct','2026-10-06 13:17:58.144492'),
(61,7,NULL,5,'10.0.0.5','DEMO{05_7}','correct','2026-10-06 13:17:58.145847'),
(62,6,NULL,5,'10.0.0.5','DEMO{05_6}','correct','2026-10-06 13:17:58.147347'),
(63,15,NULL,6,'10.0.0.6','DEMO{06_15}','correct','2026-10-06 13:17:58.148587'),
(64,10,NULL,6,'10.0.0.6','DEMO{06_10}','correct','2026-10-06 13:17:58.149826'),
(65,8,NULL,6,'10.0.0.6','DEMO{06_8}','correct','2026-10-06 13:17:58.151015'),
(66,6,NULL,6,'10.0.0.6','DEMO{06_6}','correct','2026-10-06 13:17:58.152166'),
(67,5,NULL,6,'10.0.0.6','DEMO{06_5}','correct','2026-10-06 13:17:58.153329'),
(68,4,NULL,6,'10.0.0.6','DEMO{06_4}','correct','2026-10-06 13:17:58.154652'),
(69,3,NULL,6,'10.0.0.6','DEMO{06_3}','correct','2026-10-06 13:17:58.155802'),
(70,11,NULL,6,'10.0.0.6','DEMO{06_11}','correct','2026-10-06 13:17:58.156920'),
(71,2,NULL,6,'10.0.0.6','DEMO{06_2}','correct','2026-10-06 13:17:58.158040'),
(72,10,NULL,7,'10.0.0.7','DEMO{07_10}','correct','2026-10-06 13:17:58.159223'),
(73,9,NULL,7,'10.0.0.7','DEMO{07_9}','correct','2026-10-06 13:17:58.160357'),
(74,8,NULL,7,'10.0.0.7','DEMO{07_8}','correct','2026-10-06 13:17:58.161482'),
(75,6,NULL,7,'10.0.0.7','DEMO{07_6}','correct','2026-10-06 13:17:58.162627'),
(76,12,NULL,7,'10.0.0.7','DEMO{07_12}','correct','2026-10-06 13:17:58.163760'),
(77,14,NULL,7,'10.0.0.7','DEMO{07_14}','correct','2026-10-06 13:17:58.164914'),
(78,5,NULL,7,'10.0.0.7','DEMO{07_5}','correct','2026-10-06 13:17:58.166167'),
(79,3,NULL,8,'10.0.0.8','DEMO{08_3}','correct','2026-10-06 13:17:58.167423'),
(80,2,NULL,8,'10.0.0.8','DEMO{08_2}','correct','2026-10-06 13:17:58.168546'),
(81,9,NULL,8,'10.0.0.8','DEMO{08_9}','correct','2026-10-06 13:17:58.169891'),
(82,7,NULL,8,'10.0.0.8','DEMO{08_7}','correct','2026-10-06 13:17:58.171108'),
(83,16,NULL,8,'10.0.0.8','DEMO{08_16}','correct','2026-10-06 13:17:58.172251'),
(84,6,NULL,8,'10.0.0.8','DEMO{08_6}','correct','2026-10-06 13:17:58.173391'),
(85,5,NULL,9,'10.0.0.9','DEMO{09_5}','correct','2026-10-06 13:17:58.174508'),
(86,15,NULL,9,'10.0.0.9','DEMO{09_15}','correct','2026-10-06 13:17:58.175663'),
(87,8,NULL,9,'10.0.0.9','DEMO{09_8}','correct','2026-10-06 13:17:58.176771'),
(88,7,NULL,9,'10.0.0.9','DEMO{09_7}','correct','2026-10-06 13:17:58.177877'),
(89,1,NULL,9,'10.0.0.9','DEMO{09_1}','correct','2026-10-06 13:17:58.179017'),
(90,3,NULL,10,'10.0.0.10','DEMO{10_3}','correct','2026-10-06 13:17:58.180195'),
(91,13,NULL,10,'10.0.0.10','DEMO{10_13}','correct','2026-10-06 13:17:58.181301'),
(92,9,NULL,10,'10.0.0.10','DEMO{10_9}','correct','2026-10-06 13:17:58.182411'),
(93,10,NULL,10,'10.0.0.10','DEMO{10_10}','correct','2026-10-06 13:17:58.183567'),
(94,11,NULL,11,'10.0.0.11','DEMO{11_11}','correct','2026-10-06 13:17:58.184719'),
(95,6,NULL,11,'10.0.0.11','DEMO{11_6}','correct','2026-10-06 13:17:58.185912'),
(96,12,NULL,11,'10.0.0.11','DEMO{11_12}','correct','2026-10-06 13:17:58.187068'),
(97,12,NULL,12,'10.0.0.12','DEMO{12_12}','correct','2026-10-06 13:17:58.188168'),
(98,10,NULL,12,'10.0.0.12','DEMO{12_10}','correct','2026-10-06 13:17:58.189269'),
(99,16,NULL,13,'10.0.0.13','DEMO{13_16}','correct','2026-10-06 13:17:58.190377'),
(100,15,NULL,14,'10.0.0.14','DEMO{14_15}','correct','2026-10-06 13:17:58.191441'),
(106,1,1,15,'127.0.0.1','flag{test}','incorrect','2026-10-22 16:47:09.540197'),
(107,1,1,15,'172.25.0.1','FLAG{wrong_test_flag}','incorrect','2026-10-24 10:06:05.766535');
/*!40000 ALTER TABLE `submissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tags`
--

DROP TABLE IF EXISTS `tags`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tags` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `challenge_id` int(11) DEFAULT NULL,
  `value` varchar(80) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `tags_ibfk_1` (`challenge_id`),
  CONSTRAINT `tags_ibfk_1` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tags`
--

LOCK TABLES `tags` WRITE;
/*!40000 ALTER TABLE `tags` DISABLE KEYS */;
INSERT INTO `tags` VALUES
(1,1,'baby'),
(2,2,'baby');
/*!40000 ALTER TABLE `tags` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `teams`
--

DROP TABLE IF EXISTS `teams`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `teams` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `oauth_id` int(11) DEFAULT NULL,
  `name` varchar(128) DEFAULT NULL,
  `email` varchar(128) DEFAULT NULL,
  `password` varchar(128) DEFAULT NULL,
  `secret` varchar(128) DEFAULT NULL,
  `website` varchar(128) DEFAULT NULL,
  `affiliation` varchar(128) DEFAULT NULL,
  `country` varchar(32) DEFAULT NULL,
  `hidden` tinyint(1) DEFAULT NULL,
  `banned` tinyint(1) DEFAULT NULL,
  `created` datetime(6) DEFAULT NULL,
  `captain_id` int(11) DEFAULT NULL,
  `bracket_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `id` (`id`,`oauth_id`),
  UNIQUE KEY `oauth_id` (`oauth_id`),
  KEY `team_captain_id` (`captain_id`),
  KEY `bracket_id` (`bracket_id`),
  CONSTRAINT `team_captain_id` FOREIGN KEY (`captain_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  CONSTRAINT `teams_ibfk_1` FOREIGN KEY (`bracket_id`) REFERENCES `brackets` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=46 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `teams`
--

LOCK TABLES `teams` WRITE;
/*!40000 ALTER TABLE `teams` DISABLE KEYS */;
INSERT INTO `teams` VALUES
(1,NULL,'DEMO_Squad 01','demo1@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$SIl6kR40wCNCec8kLsK44O$8dly5l/oVMDR1gyvLl257HIB2zJqbFG',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.662986',NULL,NULL),
(2,NULL,'DEMO_Squad 02','demo2@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$KMsKYXCJUsPe63QYXjogB.$y7KcZkUKSaQWi76i.rODCeyeiMrQC7C',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.664286',NULL,NULL),
(3,NULL,'DEMO_Squad 03','demo3@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$93Ac3gp7Uj6TEFrfCK3Qf.$pcxmc6Xosxxkm/nQBfdnG.kyjdue/by',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.664655',NULL,NULL),
(4,NULL,'DEMO_Squad 04','demo4@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$TJq7a0aP5gvqyGsNXbw6Iu$RVoqFLu4eCYK9wM132gqZFAzWkYhJ3y',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.665002',NULL,NULL),
(5,NULL,'DEMO_Squad 05','demo5@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$U0KfHLYbR3uEFLz71r77V.$VZ0AC3eKPUlC.onIuSEWIFvQGDeOV0K',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.665302',NULL,NULL),
(6,NULL,'DEMO_Squad 06','demo6@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$acqr7FKpWmKXmaUf3QzGCe$/T1FJeTWWAnwlN57v.pIJYT8T.llnCK',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.665605',NULL,NULL),
(7,NULL,'DEMO_Squad 07','demo7@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$579kVSGE1rx5k101vYroEe$oGw8Q3El7D/XIx6j2.pgqeUJmOLf79q',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.665878',NULL,NULL),
(8,NULL,'DEMO_Squad 08','demo8@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$.IpdJwXz3j6NyVNLFGHXou$SWuC6ebQER4zB4j9ellF8LYZRS0ghy.',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.666176',NULL,NULL),
(9,NULL,'DEMO_Squad 09','demo9@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$BwtWqk3bgJulFXEnzkg78O$kMUrqk.e2QuJNxVuFh1h6gKyo481.0G',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.666567',NULL,NULL),
(10,NULL,'DEMO_Squad 10','demo10@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$/Bz2ZSZhvBETAGhaa3VVoe$W1D5QpSTG.fWna/Xu/t4qsXq1epAQp2',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.666830',NULL,NULL),
(11,NULL,'DEMO_Squad 11','demo11@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$IL8jxGqPg7rVTUOwm3.8C.$irA5hAqvR8Psa7Yzi/xDe4KndXMKNtO',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.667094',NULL,NULL),
(12,NULL,'DEMO_Squad 12','demo12@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$a4awXvqx5ZpT.CZQIYpQa.$WCDJy.SUEBoNwnb3.1NZ7obYTBKLNgW',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.667329',NULL,NULL),
(13,NULL,'DEMO_Squad 13','demo13@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$t9QPEYicO.61eTEENto/yO$06aZzJnjLoGNrCIWNV.M3/sL8Z61v5W',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.667551',NULL,NULL),
(14,NULL,'DEMO_Squad 14','demo14@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$ujKyNwp46hM3qab69cLvXO$24cWxwznk4TcXhaMXBr1Wh/GV/F3nNC',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:13:10.667809',NULL,NULL),
(15,NULL,'TECART_Admin','admin_team@tecart.local','$bcrypt-sha256$v=2,t=2b,r=12$YiSchXNhudn8nGJCUNUcsu$YookF7OR6rFluvI3Pd7AVEH6jOhcgqy',NULL,NULL,NULL,NULL,0,0,'2026-10-06 13:14:41.251280',NULL,NULL),
(16,NULL,'team_d2993f',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$aD3Kat5mc6uF1rLjc6ncxO$JA6GM1GhhNlyXLNaeaR9dNdnlMgpiIC',NULL,NULL,NULL,NULL,0,0,'2026-10-22 16:59:33.592639',7,NULL),
(17,NULL,'Squad_86b5aa',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$j7mQAp9VSSxqh91zpY17f.$b4Tb.lpBCXV5eB5M5un2L.l2kVWuczu',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:02:41.151704',8,NULL),
(18,NULL,'Squad_f5e63c',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$azlymvlo4RDclGT7W4ziKe$6SMD64XeZ.3axw2K5bMdZlZN1ruvvDi',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:03:45.312802',9,NULL),
(19,NULL,'Squad_24d2c3',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$LQvMYdO3GA2k7ELbbDFLxO$q8WnndpPP58jyQv5kkq358FVIouUTc.',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:04:56.087292',10,NULL),
(20,NULL,'Squad_5a0209',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$lTygTgSAWqN3uPgmvfWi..$gLuWVa2lS2QNPtQEcCchp6tqlnr2PZO',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:05:41.138093',11,NULL),
(21,NULL,'Squad_78966c',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$HiEIAFt9HzQSgKUn8NfsAO$B5JpOPjbgzQp3U70uQdkx.RyuKnFziG',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:12:20.535345',12,NULL),
(22,NULL,'Squad_d2dbaf',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$Ct3OAybJ.iN6BkntlnNX0O$6ltT7uE5OvElb1fYHrjczh7IbosxBam',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:19:03.890828',13,NULL),
(23,NULL,'Squad_eaf907',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$4BMakdVQVtsn2pl6Tko75e$J4csHgy74Mad7PI4X.VItzw99zO.Gly',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:23:03.250678',14,NULL),
(24,NULL,'Squad_8e3d3e',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$oO.Yo3UVypYmHgRVGq/Fse$I3jLxgT96wD4R2CC6BIMCe7BrOjqTgi',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:23:12.655833',15,NULL),
(25,NULL,'Squad_bda6fc',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$Ft3GiC8yH1kBNpw3cc5m5.$/8jOe5SpY1boOlEbxf16UTaMk27/w26',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:23:23.913944',16,NULL),
(26,NULL,'Squad_16f3cf',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$nhQd2ZMhxxIVGzAne8tJK.$VFyP68PRQu7UHRtfzcPmr8jhB7NdgLK',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:23:55.301586',17,NULL),
(27,NULL,'Squad_7e9f6c',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$EYs99QOeRhiLfoLfw2GynO$SLSIXAW.7eH9oOrPuC55wsQQN8MkqtW',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:25:52.630887',18,NULL),
(28,NULL,'Team_usr_9d7cdf',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$sOmdT0QIs.Ay0McISiFF9u$dzJD5ik5YNH0XGmkF/m2draNBarEo8W',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:28:03.172732',24,NULL),
(29,NULL,'Squad_3750c8',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$PJTjI7xVzt5lFH9LHCL85O$AeNDu475LjH8bhRz74a4P2T71E0S42m',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:47:49.342994',33,NULL),
(30,NULL,'Squad_11aaef',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$HaLsid2gAoJHCaZ3Tnu9Le$KTyszgDVPOALYIjCWEjPQ0kljfbsLZu',NULL,NULL,NULL,NULL,0,0,'2026-10-22 17:56:17.287333',37,NULL),
(31,NULL,'Squad_851678',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$xxkd.2S2dOc73U.xGWrA6e$TYZZhLMyzDoB8su.9ukL9mj6cWkzoOG',NULL,NULL,NULL,NULL,0,0,'2026-10-22 20:37:51.842149',38,NULL),
(32,NULL,'Squad_99ad05',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$Rc6I.AqrirVHZ1qX3/kE8O$Z/bVPZIAOBlEtLKG0WpUnz3otL/B2uS',NULL,NULL,NULL,NULL,0,0,'2026-10-22 20:50:44.340939',39,NULL),
(33,NULL,'Squad_adfae4',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$p0avuKaliIUo0qc7PxqFvO$sFkkrpkqVzVWxJCb4EfRKjO9HkhdDIW',NULL,NULL,NULL,NULL,0,0,'2026-10-22 20:52:04.628497',40,NULL),
(34,NULL,'Squad_81df22',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$SC6bFKmXIoErr5FiW55Age$jhwTxJzXURkHa0hZIIbSzfPwi9/pw5W',NULL,NULL,NULL,NULL,0,0,'2026-10-22 21:15:27.534699',41,NULL),
(35,NULL,'Squad_291872',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$jLC4G7fZ.Dh41rmTBSh46e$C2zH6x5XyRisj0ju5cj/HTKAlTX1Coa',NULL,NULL,NULL,NULL,0,0,'2026-10-23 03:40:23.762951',42,NULL),
(36,NULL,'Squad_728636',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$BIrCGRqq/Jt/dho8lJdXYe$vERj8ocnoEMCIRMm46YQ.swG5lGUOSG',NULL,NULL,NULL,NULL,0,0,'2026-10-23 14:56:05.647036',43,NULL),
(37,NULL,'Squad_f260ef',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$w.Urs84RDFQWBEoH3.w19u$SqZwC7aE1nEkQzhdDty.R40b7jbgoAm',NULL,NULL,NULL,NULL,0,0,'2026-10-23 15:05:08.031037',44,NULL),
(38,NULL,'Squad_050bea',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$6P4hbvwUF3rJw9wteK88w.$o.dYpsMaTQA9HWScQXGQstm9SdOtccK',NULL,NULL,NULL,NULL,0,0,'2026-10-23 15:16:13.440013',45,NULL),
(39,NULL,'Squad_0f840d',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$8XS3SzCY01BXk9HV4EhALe$GXeOJdnIQLE9w2c0R5Aacfrrn/C9.8C',NULL,NULL,NULL,NULL,0,0,'2026-10-24 10:07:06.694796',46,NULL),
(40,NULL,'Squad_53cf4e',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$3hXyvzi5O/82pljViX3MWu$pfmRo6CCEtFB/gZth7C.dv6wSsJeFtm',NULL,NULL,NULL,NULL,0,0,'2026-10-24 10:18:44.783102',47,NULL),
(41,NULL,'Squad_5ffe11',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$NnEoFxM7Is9zbPZip6r7qO$ZSjGliW6p9F3jQXGxoZ1xCVbo/OhQwS',NULL,NULL,NULL,NULL,0,0,'2026-10-24 10:54:19.286739',48,NULL),
(42,NULL,'Squad_07137e',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$GLts66KoSOO3tar2sukZVu$4mSMsCYrEovquVExnPfFdY/WU7jtKxK',NULL,NULL,NULL,NULL,0,0,'2026-10-24 11:04:51.660143',49,NULL),
(43,NULL,'Squad_1dabd2',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$giVqUPBz1i0jVPYFd.iJru$kTUJZxepgGfgh7noR.76AbscRqXKCKm',NULL,NULL,NULL,NULL,0,0,'2026-10-24 11:29:34.414816',50,NULL),
(44,NULL,'Squad_084def',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$UYJvtgjhwoNLuqc2zyd5AO$waDifmbdT4a8eQhy14Sz4Nm1vdNseT2',NULL,NULL,NULL,NULL,0,0,'2026-10-24 11:38:31.019290',51,NULL),
(45,NULL,'Squad_acda20',NULL,'$bcrypt-sha256$v=2,t=2b,r=12$/o3UA.E69xNrAmv3c7GcUu$ugcnUqbuKfcRhLFJyNM9OZYtzbFk.iu',NULL,NULL,NULL,NULL,0,0,'2026-10-24 11:49:32.447030',52,NULL);
/*!40000 ALTER TABLE `teams` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tecart_captures`
--

DROP TABLE IF EXISTS `tecart_captures`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tecart_captures` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `submission_id` int(11) DEFAULT NULL,
  `challenge_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  `ai_source` text DEFAULT NULL,
  `file_name` text DEFAULT NULL,
  `file_path` text DEFAULT NULL,
  `file_size` int(11) DEFAULT NULL,
  `ip` varchar(46) DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `team_id` (`team_id`),
  KEY `ix_tecart_captures_challenge_id` (`challenge_id`),
  KEY `ix_tecart_captures_submission_id` (`submission_id`),
  CONSTRAINT `tecart_captures_ibfk_1` FOREIGN KEY (`submission_id`) REFERENCES `submissions` (`id`) ON DELETE CASCADE,
  CONSTRAINT `tecart_captures_ibfk_2` FOREIGN KEY (`challenge_id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE,
  CONSTRAINT `tecart_captures_ibfk_3` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `tecart_captures_ibfk_4` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tecart_captures`
--

LOCK TABLES `tecart_captures` WRITE;
/*!40000 ALTER TABLE `tecart_captures` DISABLE KEYS */;
INSERT INTO `tecart_captures` VALUES
(6,107,1,1,15,'https://chatgpt.com/share/6700abcd','my_solver.py','1/s0107/u1-t15-59ccd6c85bf843d3/my_solver.py',53,'172.25.0.1','2026-10-24 10:06:05.804876');
/*!40000 ALTER TABLE `tecart_captures` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tecart_challenges`
--

DROP TABLE IF EXISTS `tecart_challenges`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tecart_challenges` (
  `id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `tecart_challenges_ibfk_1` FOREIGN KEY (`id`) REFERENCES `challenges` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tecart_challenges`
--

LOCK TABLES `tecart_challenges` WRITE;
/*!40000 ALTER TABLE `tecart_challenges` DISABLE KEYS */;
INSERT INTO `tecart_challenges` VALUES
(1),
(2),
(3),
(4),
(5),
(6),
(7),
(8),
(9),
(10),
(11),
(12),
(13),
(14),
(15),
(16),
(20),
(21),
(22),
(23),
(24),
(25),
(26),
(27);
/*!40000 ALTER TABLE `tecart_challenges` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tokens`
--

DROP TABLE IF EXISTS `tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tokens` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` varchar(32) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `created` datetime(6) DEFAULT NULL,
  `expiration` datetime(6) DEFAULT NULL,
  `value` varchar(128) DEFAULT NULL,
  `description` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `value` (`value`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `tokens_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tokens`
--

LOCK TABLES `tokens` WRITE;
/*!40000 ALTER TABLE `tokens` DISABLE KEYS */;
/*!40000 ALTER TABLE `tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `topics`
--

DROP TABLE IF EXISTS `topics`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `topics` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `value` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `value` (`value`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `topics`
--

LOCK TABLES `topics` WRITE;
/*!40000 ALTER TABLE `topics` DISABLE KEYS */;
/*!40000 ALTER TABLE `topics` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tracking`
--

DROP TABLE IF EXISTS `tracking`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tracking` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` varchar(32) DEFAULT NULL,
  `ip` varchar(46) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  `target` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `tracking_ibfk_1` (`user_id`),
  CONSTRAINT `tracking_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=83 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tracking`
--

LOCK TABLES `tracking` WRITE;
/*!40000 ALTER TABLE `tracking` DISABLE KEYS */;
INSERT INTO `tracking` VALUES
(1,NULL,'172.25.0.1',1,'2026-10-25 13:51:02.986263',NULL),
(2,NULL,'127.0.0.1',1,'2026-10-24 09:59:39.920411',NULL),
(3,NULL,'172.25.0.1',2,'2026-10-22 16:58:03.198430',NULL),
(4,NULL,'172.25.0.1',3,'2026-10-22 16:58:15.431835',NULL),
(5,NULL,'172.25.0.1',4,'2026-10-22 16:58:27.675650',NULL),
(6,NULL,'172.25.0.1',5,'2026-10-22 16:58:37.818478',NULL),
(7,NULL,'172.25.0.1',6,'2026-10-22 16:59:06.073025',NULL),
(8,NULL,'172.25.0.1',7,'2026-10-22 16:59:33.392144',NULL),
(9,'challenges.open','172.25.0.1',7,'2026-10-22 16:59:35.003331',1),
(10,NULL,'172.25.0.1',8,'2026-10-22 17:02:40.954046',NULL),
(11,'challenges.open','172.25.0.1',8,'2026-10-22 17:02:42.490641',1),
(12,NULL,'172.25.0.1',9,'2026-10-22 17:03:45.115908',NULL),
(13,'challenges.open','172.25.0.1',9,'2026-10-22 17:03:46.651983',1),
(14,NULL,'172.25.0.1',10,'2026-10-22 17:04:55.895300',NULL),
(15,'challenges.open','172.25.0.1',10,'2026-10-22 17:04:57.436070',1),
(16,NULL,'172.25.0.1',11,'2026-10-22 17:05:40.944882',NULL),
(17,'challenges.open','172.25.0.1',11,'2026-10-22 17:05:42.488096',1),
(18,NULL,'172.25.0.1',12,'2026-10-22 17:12:20.314560',NULL),
(19,'challenges.open','172.25.0.1',12,'2026-10-22 17:12:22.166235',1),
(20,NULL,'172.25.0.1',13,'2026-10-22 17:19:03.696997',NULL),
(21,'challenges.open','172.25.0.1',13,'2026-10-22 17:19:05.240309',1),
(22,NULL,'172.25.0.1',14,'2026-10-22 17:23:03.052507',NULL),
(23,'challenges.open','172.25.0.1',14,'2026-10-22 17:23:04.616297',1),
(24,NULL,'172.25.0.1',15,'2026-10-22 17:23:12.453250',NULL),
(25,'challenges.open','172.25.0.1',15,'2026-10-22 17:23:14.008894',1),
(26,NULL,'172.25.0.1',16,'2026-10-22 17:23:23.718187',NULL),
(27,'challenges.open','172.25.0.1',16,'2026-10-22 17:23:25.301355',1),
(28,NULL,'172.25.0.1',17,'2026-10-22 17:23:55.099525',NULL),
(29,'challenges.open','172.25.0.1',17,'2026-10-22 17:23:56.655425',1),
(30,NULL,'172.25.0.1',18,'2026-10-22 17:25:52.445065',NULL),
(31,'challenges.open','172.25.0.1',18,'2026-10-22 17:25:53.931012',1),
(32,NULL,'172.25.0.1',19,'2026-10-22 17:26:03.328949',NULL),
(33,NULL,'172.25.0.1',20,'2026-10-22 17:26:17.534684',NULL),
(34,NULL,'172.25.0.1',21,'2026-10-22 17:26:23.924310',NULL),
(35,NULL,'172.25.0.1',22,'2026-10-22 17:26:50.739231',NULL),
(36,NULL,'172.25.0.1',23,'2026-10-22 17:26:59.453639',NULL),
(37,NULL,'172.25.0.1',24,'2026-10-22 17:28:02.979784',NULL),
(38,NULL,'172.25.0.1',25,'2026-10-22 17:30:52.254479',NULL),
(39,NULL,'172.25.0.1',26,'2026-10-22 17:32:39.676741',NULL),
(40,NULL,'172.25.0.1',27,'2026-10-22 17:33:01.460900',NULL),
(41,NULL,'172.25.0.1',28,'2026-10-22 17:34:19.710377',NULL),
(42,NULL,'172.25.0.1',29,'2026-10-22 17:34:26.774195',NULL),
(43,NULL,'172.25.0.1',30,'2026-10-22 17:46:27.784615',NULL),
(44,NULL,'172.25.0.1',31,'2026-10-22 17:46:34.901046',NULL),
(45,NULL,'172.25.0.1',32,'2026-10-22 17:47:29.042529',NULL),
(46,NULL,'172.25.0.1',33,'2026-10-22 17:47:49.145637',NULL),
(47,'challenges.open','172.25.0.1',33,'2026-10-22 17:47:50.719984',1),
(48,NULL,'172.25.0.1',34,'2026-10-22 17:55:42.048291',NULL),
(49,NULL,'172.25.0.1',35,'2026-10-22 17:55:52.143678',NULL),
(50,NULL,'172.25.0.1',36,'2026-10-22 17:55:59.287318',NULL),
(51,NULL,'172.25.0.1',37,'2026-10-22 17:56:17.091701',NULL),
(52,'challenges.open','172.25.0.1',37,'2026-10-22 17:56:18.657552',1),
(53,NULL,'172.25.0.1',38,'2026-10-22 20:37:51.655889',NULL),
(54,'challenges.open','172.25.0.1',38,'2026-10-22 20:37:53.225137',1),
(55,NULL,'172.25.0.1',39,'2026-10-22 20:50:44.141922',NULL),
(56,'challenges.open','172.25.0.1',39,'2026-10-22 20:50:45.710853',1),
(57,NULL,'172.25.0.1',40,'2026-10-22 20:52:04.437788',NULL),
(58,'challenges.open','172.25.0.1',40,'2026-10-22 20:52:05.959931',1),
(59,NULL,'172.25.0.1',41,'2026-10-22 21:15:27.334027',NULL),
(60,'challenges.open','172.25.0.1',41,'2026-10-22 21:15:28.890569',1),
(61,NULL,'172.25.0.1',42,'2026-10-23 03:40:23.575897',NULL),
(62,'challenges.open','172.25.0.1',42,'2026-10-23 03:40:25.094840',1),
(63,NULL,'172.25.0.1',43,'2026-10-23 14:56:05.453367',NULL),
(64,'challenges.open','172.25.0.1',43,'2026-10-23 14:56:07.042227',1),
(65,NULL,'172.25.0.1',44,'2026-10-23 15:05:07.830142',NULL),
(66,'challenges.open','172.25.0.1',44,'2026-10-23 15:05:09.428638',1),
(67,NULL,'172.25.0.1',45,'2026-10-23 15:16:13.238042',NULL),
(68,'challenges.open','172.25.0.1',45,'2026-10-23 15:16:14.842041',1),
(69,NULL,'172.25.0.1',46,'2026-10-24 10:07:06.494781',NULL),
(70,'challenges.open','172.25.0.1',46,'2026-10-24 10:07:08.054935',1),
(71,NULL,'172.25.0.1',47,'2026-10-24 10:18:44.583058',NULL),
(72,'challenges.open','172.25.0.1',47,'2026-10-24 10:18:46.121678',1),
(73,NULL,'172.25.0.1',48,'2026-10-24 10:54:19.081154',NULL),
(74,'challenges.open','172.25.0.1',48,'2026-10-24 10:54:20.748891',1),
(75,NULL,'172.25.0.1',49,'2026-10-24 11:04:51.456658',NULL),
(76,'challenges.open','172.25.0.1',49,'2026-10-24 11:04:53.023665',1),
(77,NULL,'172.25.0.1',50,'2026-10-24 11:29:34.211853',NULL),
(78,'challenges.open','172.25.0.1',50,'2026-10-24 11:29:35.796503',1),
(79,NULL,'172.25.0.1',51,'2026-10-24 11:38:30.823483',NULL),
(80,'challenges.open','172.25.0.1',51,'2026-10-24 11:38:32.409285',1),
(81,NULL,'172.25.0.1',52,'2026-10-24 11:49:32.246739',NULL),
(82,'challenges.open','172.25.0.1',52,'2026-10-24 11:49:33.834305',1);
/*!40000 ALTER TABLE `tracking` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `unlocks`
--

DROP TABLE IF EXISTS `unlocks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `unlocks` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  `target` int(11) DEFAULT NULL,
  `date` datetime(6) DEFAULT NULL,
  `type` varchar(32) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `unlocks_ibfk_1` (`team_id`),
  KEY `unlocks_ibfk_2` (`user_id`),
  CONSTRAINT `unlocks_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`) ON DELETE CASCADE,
  CONSTRAINT `unlocks_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `unlocks`
--

LOCK TABLES `unlocks` WRITE;
/*!40000 ALTER TABLE `unlocks` DISABLE KEYS */;
/*!40000 ALTER TABLE `unlocks` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `oauth_id` int(11) DEFAULT NULL,
  `name` varchar(128) DEFAULT NULL,
  `password` varchar(128) DEFAULT NULL,
  `email` varchar(128) DEFAULT NULL,
  `type` varchar(80) DEFAULT NULL,
  `secret` varchar(128) DEFAULT NULL,
  `website` varchar(128) DEFAULT NULL,
  `affiliation` varchar(128) DEFAULT NULL,
  `country` varchar(32) DEFAULT NULL,
  `hidden` tinyint(1) DEFAULT NULL,
  `banned` tinyint(1) DEFAULT NULL,
  `verified` tinyint(1) DEFAULT NULL,
  `team_id` int(11) DEFAULT NULL,
  `created` datetime(6) DEFAULT NULL,
  `language` varchar(32) DEFAULT NULL,
  `bracket_id` int(11) DEFAULT NULL,
  `change_password` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `id` (`id`,`oauth_id`),
  UNIQUE KEY `oauth_id` (`oauth_id`),
  KEY `team_id` (`team_id`),
  KEY `bracket_id` (`bracket_id`),
  CONSTRAINT `users_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`),
  CONSTRAINT `users_ibfk_2` FOREIGN KEY (`bracket_id`) REFERENCES `brackets` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=53 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES
(1,NULL,'admin','$bcrypt-sha256$v=2,t=2b,r=12$tnSxRDSBpwD21YgmpKR6wu$I1FKrq6CZcSd2VyNhOI04aoypnesM8a','admin@tecart.local','admin',NULL,NULL,NULL,NULL,1,0,1,15,'2026-10-06 11:50:15.852877',NULL,NULL,0),
(2,NULL,'testuser_b3e838','$bcrypt-sha256$v=2,t=2b,r=12$cpk8RukvtVfNJuNxHfoQru$RjNNipc.TZTOfJiDdefjBLhZRRAr4qG','testuser_b3e838@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 16:58:03.134917',NULL,NULL,0),
(3,NULL,'testuser_1377aa','$bcrypt-sha256$v=2,t=2b,r=12$ceig9tlYiz8rLB/Ojs9vwe$WB/0huxJ2dWomObd.6sB8Tutw/jonEK','testuser_1377aa@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 16:58:15.365034',NULL,NULL,0),
(4,NULL,'testuser_c8a4f3','$bcrypt-sha256$v=2,t=2b,r=12$XiDHPaSU.UbDODF9vtbode$0CX2XUmPyjSUWkgCtcX2eucvqOVVN42','testuser_c8a4f3@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 16:58:27.613463',NULL,NULL,0),
(5,NULL,'testuser_c4f0c7','$bcrypt-sha256$v=2,t=2b,r=12$6q9P3SE3yMQUzzUDvBXq1.$DhgirTMtwtwFbh1PeKU/k/tis9x9f5S','testuser_c4f0c7@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 16:58:37.689267',NULL,NULL,0),
(6,NULL,'testuser_c13455','$bcrypt-sha256$v=2,t=2b,r=12$KAQ8oB4fpGyQDUZzHeF4lO$gBYSzTTqywvDNtXIoGhpcdtKISPPkGq','testuser_c13455@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 16:59:06.046444',NULL,NULL,0),
(7,NULL,'user_af82a3','$bcrypt-sha256$v=2,t=2b,r=12$7z1epPktfu2E2z/rBvrJFO$EKoS3BvP9MCJEdEEstGpA8OOOjDeXUe','user_af82a3@test.local','user',NULL,NULL,NULL,NULL,0,0,0,16,'2026-10-22 16:59:32.131376',NULL,NULL,0),
(8,NULL,'challenger_86b5aa','$bcrypt-sha256$v=2,t=2b,r=12$yVApsnW8pxn0vGvngLPELO$u67tGzxki5y.7EAutBRBjKVRtf3H0YC','challenger_86b5aa@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,17,'2026-10-22 17:02:39.459434',NULL,NULL,0),
(9,NULL,'challenger_f5e63c','$bcrypt-sha256$v=2,t=2b,r=12$UE3ydauwlB3jVNw0VSTCue$b18NMzEUTNpTBadiW1zlvJIq.HvU8xy','challenger_f5e63c@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,18,'2026-10-22 17:03:43.850487',NULL,NULL,0),
(10,NULL,'challenger_24d2c3','$bcrypt-sha256$v=2,t=2b,r=12$TjIFCpItisDCguaiWfAbu.$LHQOPtMEx7C6Ig/AEyoAw5b3DNvlwje','challenger_24d2c3@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,19,'2026-10-22 17:04:54.630293',NULL,NULL,0),
(11,NULL,'challenger_5a0209','$bcrypt-sha256$v=2,t=2b,r=12$yBODxq.CRMrSQgj80f/nPu$3UoqUXwVkY8P9XJn0XZ/OLpRCwUemaC','challenger_5a0209@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,20,'2026-10-22 17:05:39.672685',NULL,NULL,0),
(12,NULL,'challenger_78966c','$bcrypt-sha256$v=2,t=2b,r=12$i67IToT4wcLFvEZl1mn76e$UrNTs3zlA9kGWRcOH05f5CzmSkQbQ4G','challenger_78966c@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,21,'2026-10-22 17:12:18.962933',NULL,NULL,0),
(13,NULL,'challenger_d2dbaf','$bcrypt-sha256$v=2,t=2b,r=12$Zmib7Y/uQi5mw9CpnXYW3.$Lrb49Gn//njs7hZjs4XXF84FuP5CsOO','challenger_d2dbaf@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,22,'2026-10-22 17:19:02.407266',NULL,NULL,0),
(14,NULL,'challenger_eaf907','$bcrypt-sha256$v=2,t=2b,r=12$GhOZpf6YMZuohVFXdPAlh.$rFgoXkXifPa3E5JGDqbWtfFCIGql.fO','challenger_eaf907@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,23,'2026-10-22 17:23:01.788936',NULL,NULL,0),
(15,NULL,'challenger_8e3d3e','$bcrypt-sha256$v=2,t=2b,r=12$U1A4uB8riti2o9O3.0gHeO$9ZqscKv/kAOOl3rksFbL/pGYq.VHHNi','challenger_8e3d3e@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,24,'2026-10-22 17:23:11.142462',NULL,NULL,0),
(16,NULL,'challenger_bda6fc','$bcrypt-sha256$v=2,t=2b,r=12$Maege5FeEZQPqJ2U/gmNpu$uUi2TFjSRBnJUgDIgM/O72sgyA8nAv6','challenger_bda6fc@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,25,'2026-10-22 17:23:22.448836',NULL,NULL,0),
(17,NULL,'challenger_16f3cf','$bcrypt-sha256$v=2,t=2b,r=12$kxvOI1VJwFpgg.hdlSnlbu$2BFaqjlfEOTWoLTSjYiICXLCoILd0OS','challenger_16f3cf@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,26,'2026-10-22 17:23:53.793948',NULL,NULL,0),
(18,NULL,'challenger_7e9f6c','$bcrypt-sha256$v=2,t=2b,r=12$AMV6ew8fI35AHrxAIgz3t.$3WVO0i89qlyE0Z7GXQ3Dp/mkWGyHQDy','challenger_7e9f6c@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,27,'2026-10-22 17:25:51.192924',NULL,NULL,0),
(19,NULL,'rev_46dde6','$bcrypt-sha256$v=2,t=2b,r=12$/MpLOKE.x/d9kGMgFumqH.$tzkw/hgtqguC5c2d7k.mRlQiZTRMDrW','rev_46dde6@test.com','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:26:03.305943',NULL,NULL,0),
(20,NULL,'rev_dc55e6','$bcrypt-sha256$v=2,t=2b,r=12$bspJAt5.XHWjrpIxc874ou$ZgLtQnoxcE9hBulHAEK8UqXX4DpevL6','rev_dc55e6@test.com','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:26:17.506055',NULL,NULL,0),
(21,NULL,'challenger_prof_2940b8','$bcrypt-sha256$v=2,t=2b,r=12$Wk9MZOCmiY.geH7Ko3aPIu$uW0ULa4kAoLOSA4uWCPqr76Er7sTDuS','challenger_prof_2940b8@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:26:23.900528',NULL,NULL,0),
(22,NULL,'challenger_prof_585c10','$bcrypt-sha256$v=2,t=2b,r=12$ZLVehc/Rfxgc8NMo.LPbxe$W0cb7PW..BkIkFoohItYpVhg4hAhYT6','challenger_prof_585c10@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:26:50.703557',NULL,NULL,0),
(23,NULL,'usr_c77db0','$bcrypt-sha256$v=2,t=2b,r=12$UjyQIY.WOhSP6U9iQ6.A8O$U/D1Hrmni2rmmuEgQsfdahk8NpYZusC','usr_c77db0@test.com','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:26:59.383842',NULL,NULL,0),
(24,NULL,'usr_9d7cdf','$bcrypt-sha256$v=2,t=2b,r=12$gLBx.32.uQSeg8VLJ/G2VO$s3RPJvMe8wqeBxof1yuTBBW0hdemuxu','usr_9d7cdf@test.com','user',NULL,NULL,NULL,NULL,0,0,0,28,'2026-10-22 17:28:02.799565',NULL,NULL,0),
(25,NULL,'prof_c84065','$bcrypt-sha256$v=2,t=2b,r=12$LF18iA30f/y5U9d8DR6q6O$j.ubBzGzDxv9UQMVzw.XsJAch6l4rGW','prof_c84065@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:30:52.227010',NULL,NULL,0),
(26,NULL,'ch_prof_d427da','$bcrypt-sha256$v=2,t=2b,r=12$6/2k1mZvbH8xjjLZd5G7y.$/m/FZRoEj4ToLI2eBOHMU5ZrKfyFT/i','ch_prof_d427da@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:32:39.655506',NULL,NULL,0),
(27,NULL,'prof_42e2bb','$bcrypt-sha256$v=2,t=2b,r=12$EqOb4pz2OAlfm8asp8gWsu$Boy4brpKIrkWHFhYNDfSYnrQ9zicn7C','prof_42e2bb@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:33:01.402839',NULL,NULL,0),
(28,NULL,'arr_7d53c4','$bcrypt-sha256$v=2,t=2b,r=12$7IJdxDZ0NquLKki9Y3y3V.$L9WPj77USkjfWHP.iPPTUVqqSbjr0/u','arr_7d53c4@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:34:19.687784',NULL,NULL,0),
(29,NULL,'ch_prof_e8c7b3','$bcrypt-sha256$v=2,t=2b,r=12$XCZrYPPw0TleJSqnTlt8c.$HiFJNpZJZZu1mCiAjgRZj9V6VvVu8Ru','ch_prof_e8c7b3@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:34:26.746892',NULL,NULL,0),
(30,NULL,'arr_772e3e','$bcrypt-sha256$v=2,t=2b,r=12$W7p11BZSj4kaUAYujXqZOe$69RdZJCMuxih2vRzUuk19JpkKmihZfu','arr_772e3e@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:46:27.756742',NULL,NULL,0),
(31,NULL,'ch_prof_220446','$bcrypt-sha256$v=2,t=2b,r=12$u5jXn.rpTSdnIyydV8JC2e$hcmZ2RjOui3FvcIGksqeVHfGVqwlQ7C','ch_prof_220446@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:46:34.876514',NULL,NULL,0),
(32,NULL,'tst_e82446','$bcrypt-sha256$v=2,t=2b,r=12$e6gG.p8FbmAlBI0KU8LVZ.$8ic73E0014jETF.ZqpLSlkbfcj7owDm','tst_e82446@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:47:29.015334',NULL,NULL,0),
(33,NULL,'challenger_3750c8','$bcrypt-sha256$v=2,t=2b,r=12$HivCLgwUT00XTki0e3HGdu$KUvfle5A06/SrvT2mlLpHzsErfJr1Pu','challenger_3750c8@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,29,'2026-10-22 17:47:47.866313',NULL,NULL,0),
(34,NULL,'tst_9bd79e','$bcrypt-sha256$v=2,t=2b,r=12$65.QWumstslts98hIy9zne$GuX0bOU5YCryqgUOC9pqNh5Ti7DgeLi','tst_9bd79e@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:55:42.019247',NULL,NULL,0),
(35,NULL,'arr_ff6e59','$bcrypt-sha256$v=2,t=2b,r=12$PS30SRRv6mLW18i0DxdZI.$p5nLjol44Zh16V.o4p5vZbKBAbrTXry','arr_ff6e59@test.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:55:52.115831',NULL,NULL,0),
(36,NULL,'ch_prof_ae5b12','$bcrypt-sha256$v=2,t=2b,r=12$5SV8apcI3Co1IhxplW7dmu$TkeR8uC/QVBI2fIN/3zzCfBkhXOJ.IW','ch_prof_ae5b12@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,NULL,'2026-10-22 17:55:59.261315',NULL,NULL,0),
(37,NULL,'challenger_11aaef','$bcrypt-sha256$v=2,t=2b,r=12$3H/yJvPq7zSyNWbhsoXoEu$/kXphVmEoc7Rq6oWMkNrDhXPUX.YWSy','challenger_11aaef@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,30,'2026-10-22 17:56:15.803708',NULL,NULL,0),
(38,NULL,'challenger_851678','$bcrypt-sha256$v=2,t=2b,r=12$EJovhm1n3jSG3UiD0J1zZO$ypKoP.m4AmYOb7wzHcIlIMNAq5LRzBS','challenger_851678@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,31,'2026-10-22 20:37:50.316308',NULL,NULL,0),
(39,NULL,'challenger_99ad05','$bcrypt-sha256$v=2,t=2b,r=12$7/eFPhEJVOsFaDDqatNHmu$TJOY5hZKRgU58uO6UD9qpsEKf.mxY7i','challenger_99ad05@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,32,'2026-10-22 20:50:42.851243',NULL,NULL,0),
(40,NULL,'challenger_adfae4','$bcrypt-sha256$v=2,t=2b,r=12$zc/YLQW/WG8djZq88Vo8bO$hzxOCF0aBPj/dbEGm1NOpZSw47CgZEW','challenger_adfae4@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,33,'2026-10-22 20:52:03.155608',NULL,NULL,0),
(41,NULL,'challenger_81df22','$bcrypt-sha256$v=2,t=2b,r=12$WBcLvwjnSuxr1RmRCOtlo.$1tcsrxrYDqEwVUGGymzfKwoZBwIuXLC','challenger_81df22@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,34,'2026-10-22 21:15:26.029025',NULL,NULL,0),
(42,NULL,'challenger_291872','$bcrypt-sha256$v=2,t=2b,r=12$9UMG55Y45hYzhtbxq09Lb.$MRqr4aV2TO5.zcWlRLVI8e5PPnxScl2','challenger_291872@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,35,'2026-10-23 03:40:22.313268',NULL,NULL,0),
(43,NULL,'challenger_728636','$bcrypt-sha256$v=2,t=2b,r=12$gpESDeOfPAhT4LfxJkG3Iu$y3.GrnzpbOPtvfSL.X.uR4vgAGEERuO','challenger_728636@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,36,'2026-10-23 14:56:04.136831',NULL,NULL,0),
(44,NULL,'challenger_f260ef','$bcrypt-sha256$v=2,t=2b,r=12$TfO9thHOAYJvOs2uWcT7w.$dHVrEWxtdUE4pe93GIt39GdlN/W1AqO','challenger_f260ef@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,37,'2026-10-23 15:05:06.542829',NULL,NULL,0),
(45,NULL,'challenger_050bea','$bcrypt-sha256$v=2,t=2b,r=12$9L7DOBaMbSmNGcRSLp1bqO$SNSwZQUgf4v7uybZ6ffv3FOhtnduKvu','challenger_050bea@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,38,'2026-10-23 15:16:11.958961',NULL,NULL,0),
(46,NULL,'challenger_0f840d','$bcrypt-sha256$v=2,t=2b,r=12$bG6J9u8qgZXtiNhNNyVcPO$bG/zsqpPKCaJrfxaWJ2Ty34cz/BFejO','challenger_0f840d@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,39,'2026-10-24 10:07:05.209684',NULL,NULL,0),
(47,NULL,'challenger_53cf4e','$bcrypt-sha256$v=2,t=2b,r=12$SZj0qTbDJhr2cSAROcus2O$zxkag5f9QRVSabu0p1wkWuoBoURWPTi','challenger_53cf4e@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,40,'2026-10-24 10:18:43.299293',NULL,NULL,0),
(48,NULL,'challenger_5ffe11','$bcrypt-sha256$v=2,t=2b,r=12$ltmgnFWL8FTFcx3Sj865PO$fbwsgc.xUXFndunLdio7pyOiIE/R.FW','challenger_5ffe11@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,41,'2026-10-24 10:54:17.796875',NULL,NULL,0),
(49,NULL,'challenger_07137e','$bcrypt-sha256$v=2,t=2b,r=12$fncBGqrFA1FPsVW6Yi.Isu$uS7n7NtmixPq39KNx0q59Qy.6e.c8F6','challenger_07137e@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,42,'2026-10-24 11:04:50.178109',NULL,NULL,0),
(50,NULL,'challenger_1dabd2','$bcrypt-sha256$v=2,t=2b,r=12$NJwur5fqxXs7MoVYBVEBEu$D9gI.IYkm8vHecU3WjWdFkRgfSOrC5q','challenger_1dabd2@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,43,'2026-10-24 11:29:32.896685',NULL,NULL,0),
(51,NULL,'challenger_084def','$bcrypt-sha256$v=2,t=2b,r=12$BnULAuvrsgsSSqbSUlGaau$Kh7YU1f0hxZABeogGQNvUIEzn6OXdba','challenger_084def@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,44,'2026-10-24 11:38:29.565250',NULL,NULL,0),
(52,NULL,'challenger_acda20','$bcrypt-sha256$v=2,t=2b,r=12$X.Pt85hRx8ThW6vkIfi3AO$w2ChRI50tx1ml2IIvdoGX0cuxP9DqRy','challenger_acda20@tecfest.local','user',NULL,NULL,NULL,NULL,0,0,0,45,'2026-10-24 11:49:30.980774',NULL,NULL,0);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-25 14:03:23
