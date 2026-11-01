CREATE TABLE `cloud_books` (
	`id` text PRIMARY KEY NOT NULL,
	`owner` text NOT NULL,
	`device` text NOT NULL,
	`name` text NOT NULL,
	`seq` integer DEFAULT 0 NOT NULL,
	`head` text NOT NULL,
	`created` text NOT NULL,
	`updated` text NOT NULL
);
--> statement-breakpoint
CREATE INDEX `cloud_books_owner` ON `cloud_books` (`owner`);--> statement-breakpoint
CREATE TABLE `cloud_chunks` (
	`book` text NOT NULL,
	`start_seq` integer NOT NULL,
	`end_seq` integer NOT NULL,
	`data` text NOT NULL,
	`digest` text NOT NULL,
	`created` text NOT NULL,
	PRIMARY KEY(`book`, `start_seq`),
	FOREIGN KEY (`book`) REFERENCES `cloud_books`(`id`) ON UPDATE no action ON DELETE no action
);
