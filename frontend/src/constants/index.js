// API Configuration
export const API_BASE_URL = '/api'

// Status Colors
export const STATUS_COLORS = {
  solved: '#4caf50',
  failed: '#f44336',
  partial: '#ff9800',
  default: '#666',
}

// Difficulty Colors
export const DIFFICULTY_COLORS = {
  easy: '#4caf50',
  medium: '#ff9800',
  hard: '#f44336',
}

// Concept Types (human-readable)
export const CONCEPT_TYPES = {
  array: 'Array',
  string: 'String',
  linked_list: 'Linked List',
  tree: 'Tree',
  graph: 'Graph',
  dp: 'Dynamic Programming',
  greedy: 'Greedy',
  backtracking: 'Backtracking',
  binary_search: 'Binary Search',
  two_pointers: 'Two Pointers',
  sliding_window: 'Sliding Window',
  heap: 'Heap',
  hash_table: 'Hash Table',
  math: 'Math',
  bit_manipulation: 'Bit Manipulation',
}

// Difficulty Levels
export const DIFFICULTY_LEVELS = ['easy', 'medium', 'hard']

// Solution Statuses
export const SOLUTION_STATUSES = {
  SOLVED: 'solved',
  FAILED: 'failed',
  PARTIAL: 'partial',
}

// Time Formatting
export const TIME_FORMATS = {
  SHORT: 'MMM dd, yyyy',
  LONG: 'MMM dd, yyyy HH:mm',
  FULL: 'MMMM dd, yyyy HH:mm:ss',
}

// Code Editor Defaults
export const EDITOR_DEFAULTS = {
  language: 'python',
  theme: 'vs-dark',
  fontSize: 14,
  minimap: false,
}

// Pagination Defaults
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 20,
  MAX_PAGE_SIZE: 100,
}

// Local Storage Keys
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'token',
  USER_PREFERENCES: 'userPreferences',
}

// Routes
export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  PROBLEMS: '/',
  PROBLEM_DETAIL: (id) => `/problems/${id}`,
  ANALYTICS: '/analytics',
}

// Chart Colors
export const CHART_COLORS = {
  primary: '#2c3e50',
  success: '#4caf50',
  warning: '#ff9800',
  error: '#f44336',
  info: '#2196f3',
  secondary: '#9b59b6',
}

