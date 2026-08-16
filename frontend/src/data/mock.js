export const students = [
  {
    id: 1,
    name: 'Ananya R.',
    year: '3rd Year · CSE',
    matchScore: 92,
    rating: 4.8,
    ratingCount: 14,
    teaches: [{ label: 'Photoshop', level: 'Advanced' }, { label: 'UI Design', level: 'Intermediate' }],
    learns: [{ label: 'DSA', level: 'Beginner' }, { label: 'German', level: 'Beginner' }],
  },
  {
    id: 2,
    name: 'Karthik M.',
    year: '2nd Year · ECE',
    matchScore: 87,
    rating: 4.5,
    ratingCount: 9,
    teaches: [{ label: 'Guitar', level: 'Advanced' }],
    learns: [{ label: 'Python', level: 'Beginner' }, { label: 'Public Speaking', level: 'Beginner' }],
  },
  {
    id: 3,
    name: 'Divya S.',
    year: '4th Year · CSE',
    matchScore: 78,
    rating: 4.9,
    ratingCount: 21,
    teaches: [{ label: 'DSA', level: 'Advanced' }, { label: 'System Design', level: 'Intermediate' }],
    learns: [{ label: 'Photography', level: 'Beginner' }],
  },
  {
    id: 4,
    name: 'Rehan K.',
    year: '1st Year · IT',
    matchScore: 71,
    rating: 4.2,
    ratingCount: 5,
    teaches: [{ label: 'Chess', level: 'Advanced' }, { label: 'Excel', level: 'Intermediate' }],
    learns: [{ label: 'Guitar', level: 'Beginner' }, { label: 'DSA', level: 'Beginner' }],
  },
]

export const mySessions = [
  { id: 1, withName: 'Ananya R.', skill: 'DSA', time: 'Today · 5:00 PM', status: 'pending' },
  { id: 2, withName: 'Karthik M.', skill: 'Guitar Basics', time: 'Tomorrow · 6:30 PM', status: 'accepted' },
  { id: 3, withName: 'Divya S.', skill: 'System Design', time: 'Sat · 11:00 AM', status: 'completed' },
]

export const leaderboard = [
  { rank: 1, name: 'Divya S.', points: 980, sessionsTaught: 34, badges: ['Top Mentor'] },
  { rank: 2, name: 'Ananya R.', points: 860, sessionsTaught: 27, badges: ['Streak x5'] },
  { rank: 3, name: 'Karthik M.', points: 640, sessionsTaught: 19, badges: [] },
  { rank: 4, name: 'You', points: 420, sessionsTaught: 11, badges: ['5 Skills Taught'] },
  { rank: 5, name: 'Rehan K.', points: 310, sessionsTaught: 6, badges: [] },
]
