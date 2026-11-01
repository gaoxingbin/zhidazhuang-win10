DROP INDEX `sync_events_id`;--> statement-breakpoint
CREATE UNIQUE INDEX `sync_events_id` ON `sync_events` (`book`,`event_id`);