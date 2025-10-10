export type OpenF1Session = {
  meeting_key: number;
  meeting_name: string;
  session_name: string;
  circuit_short_name: string;
  country_code: string;
  date_start: string;
};

export type OpenF1Meeting = {
  meeting_key: number;
  meeting_name: string;
  circuit_short_name: string;
  country_code: string;
  date_start: string;
};

export type OpenF1Driver = {
  full_name: string;
  driver_number: number;
  country_code: string;
  // Other fields omitted for brevity
};
