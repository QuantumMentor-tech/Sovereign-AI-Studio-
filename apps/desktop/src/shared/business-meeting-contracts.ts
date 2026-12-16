export interface BusinessMeetingAgenda {
  meeting_agenda_id: string;
  project_id: string;
  title: string;
  objective: string;
  participants: string[];
  topics: string[];
  revision: number;
  created_at: string;
}

export interface BusinessMeetingNotes {
  meeting_notes_id: string;
  project_id: string;
  title: string;
  participants: string[];
  summary: string;
  decisions: string[];
  action_items: string[];
  revision: number;
  created_at: string;
}
