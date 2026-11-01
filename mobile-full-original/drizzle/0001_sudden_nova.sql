CREATE TABLE `sync_accounts` (
	`owner` text PRIMARY KEY NOT NULL,
	`active_book` text NOT NULL,
	`updated` text NOT NULL
);
--> statement-breakpoint
CREATE TABLE `sync_books` (
	`id` text PRIMARY KEY NOT NULL,
	`owner` text NOT NULL,
	`name` text NOT NULL,
	`base_book` text NOT NULL,
	`base_seq` integer NOT NULL,
	`base_head` text NOT NULL,
	`seq` integer NOT NULL,
	`head` text NOT NULL,
	`created` text NOT NULL,
	`updated` text NOT NULL
);
--> statement-breakpoint
CREATE INDEX `sync_books_owner` ON `sync_books` (`owner`);--> statement-breakpoint
CREATE TABLE `sync_events` (
	`book` text NOT NULL,
	`seq` integer NOT NULL,
	`event_id` text NOT NULL,
	`data` text NOT NULL,
	PRIMARY KEY(`book`, `seq`),
	FOREIGN KEY (`book`) REFERENCES `sync_books`(`id`) ON UPDATE no action ON DELETE no action
);
--> statement-breakpoint
CREATE INDEX `sync_events_id` ON `sync_events` (`book`,`event_id`);