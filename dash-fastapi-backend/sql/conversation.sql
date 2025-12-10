-- ----------------------------
-- 会话表
-- ----------------------------
DROP TABLE IF EXISTS `conversations`;
CREATE TABLE `conversations` (
  `conversation_id` int NOT NULL AUTO_INCREMENT COMMENT '会话ID',
  `user_id` int NOT NULL COMMENT '用户ID',
  `title` varchar(255) NOT NULL COMMENT '会话标题',
  `status` char(1) DEFAULT '0' COMMENT '会话状态（0正常 1结束）',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0代表存在 2代表删除）',
  `create_by` varchar(64) DEFAULT '' COMMENT '创建者',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_by` varchar(64) DEFAULT '' COMMENT '更新者',
  `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  PRIMARY KEY (`conversation_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_create_time` (`create_time`),
  CONSTRAINT `fk_conversation_user` FOREIGN KEY (`user_id`) REFERENCES `sys_user` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COMMENT='会话表';

-- ----------------------------
-- 消息表
-- ----------------------------
DROP TABLE IF EXISTS `messages`;
CREATE TABLE `messages` (
  `message_id` int NOT NULL AUTO_INCREMENT COMMENT '消息ID',
  `conversation_id` int NOT NULL COMMENT '会话ID',
  `role` varchar(20) NOT NULL COMMENT '角色（user/assistant/system）',
  `seq` int NOT NULL COMMENT '消息顺序',
  `del_flag` char(1) DEFAULT '0' COMMENT '删除标志（0代表存在 2代表删除）',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`message_id`),
  KEY `idx_conversation_id` (`conversation_id`),
  KEY `idx_seq` (`seq`),
  KEY `idx_create_time` (`create_time`),
  CONSTRAINT `fk_message_conversation` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`conversation_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COMMENT='消息表';

-- ----------------------------
-- 消息内容表
-- ----------------------------
DROP TABLE IF EXISTS `message_contents`;
CREATE TABLE `message_contents` (
  `content_id` int NOT NULL AUTO_INCREMENT COMMENT '内容ID',
  `message_id` int NOT NULL COMMENT '消息ID',
  `content_type` varchar(20) NOT NULL COMMENT '内容类型（text/image/file）',
  `text` longtext COMMENT '文本内容',
  `image_url` varchar(500) COMMENT '图片URL',
  `file_url` varchar(500) COMMENT '文件URL',
  `seq` int NOT NULL COMMENT '内容顺序',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`content_id`),
  KEY `idx_message_id` (`message_id`),
  KEY `idx_seq` (`seq`),
  CONSTRAINT `fk_content_message` FOREIGN KEY (`message_id`) REFERENCES `messages` (`message_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COMMENT='消息内容表';

-- ----------------------------
-- 添加权限菜单SQL（可选）
-- ----------------------------
-- INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`)
-- VALUES 
-- ('会话管理', 1, 10, 'conversation', 'conversation/conversation/index', 1, 0, 'C', '0', '0', 'conversation:list', '#', 'admin', now(), 'admin', now(), '会话管理菜单'),
-- ('会话列表', 1000, 1, '', '', 1, 0, 'F', '0', '0', 'conversation:list', '#', 'admin', now(), 'admin', now(), '会话列表'),
-- ('会话查询', 1000, 2, '', '', 1, 0, 'F', '0', '0', 'conversation:query', '#', 'admin', now(), 'admin', now(), '会话查询'),
-- ('会话新增', 1000, 3, '', '', 1, 0, 'F', '0', '0', 'conversation:add', '#', 'admin', now(), 'admin', now(), '会话新增'),
-- ('会话修改', 1000, 4, '', '', 1, 0, 'F', '0', '0', 'conversation:edit', '#', 'admin', now(), 'admin', now(), '会话修改'),
-- ('会话删除', 1000, 5, '', '', 1, 0, 'F', '0', '0', 'conversation:remove', '#', 'admin', now(), 'admin', now(), '会话删除'),
-- ('消息管理', 1000, 6, '', '', 1, 0, 'F', '0', '0', 'conversation:message:list', '#', 'admin', now(), 'admin', now(), '消息管理'),
-- ('消息新增', 1000, 7, '', '', 1, 0, 'F', '0', '0', 'conversation:message:add', '#', 'admin', now(), 'admin', now(), '消息新增'),
-- ('消息修改', 1000, 8, '', '', 1, 0, 'F', '0', '0', 'conversation:message:edit', '#', 'admin', now(), 'admin', now(), '消息修改'),
-- ('消息删除', 1000, 9, '', '', 1, 0, 'F', '0', '0', 'conversation:message:remove', '#', 'admin', now(), 'admin', now(), '消息删除');
