# Instagram GraphQL Document ID Reference Guide

## 🔍 How to Identify Different Doc IDs

Instagram uses different `doc_id` values for different types of GraphQL queries:

### **Common GraphQL Endpoints:**

1. **User Profile Data** (`ProfilePage`)
   - Gets: username, bio, follower count, profile pic
   - Network tab: Look for requests with `ProfilePage` or `user` in response
   - Variables usually include: `{"username": "target_user"}`

2. **User Media/Posts** (`UserMedia` or `Timeline`)
   - Gets: recent posts, images, videos
   - Network tab: Look for requests returning media arrays
   - Variables include: `{"id": "user_id", "first": 12}`

3. **Post Details** (`PostPage`)
   - Gets: individual post data, comments, likes
   - Variables include: `{"shortcode": "post_shortcode"}`

4. **Stories** (`ReelsTray`)
   - Gets: user stories
   - Variables include: `{"reel_ids": ["user_id"]}`

5. **Followers/Following** (`UserFollowers` or `UserFollowing`)
   - Gets: follower/following lists
   - Variables include: `{"id": "user_id", "first": 24}`

## 🎯 How to Identify What Your Doc ID Does:

### Method 1: Check Network Response
1. Open Instagram profile in browser
2. Open Developer Tools → Network tab
3. Look for GraphQL requests
4. Check the **Response** tab to see what data is returned
5. Match the doc_id with the type of data

### Method 2: Check Request Variables
Look at the request payload to see what variables are sent:
- Profile queries: `{"username": "..."}`
- Media queries: `{"id": "...", "first": 12}`
- Post queries: `{"shortcode": "..."}`

## 🔧 Your Doc ID Analysis

**Your provided Doc ID: `29212911238354531`**

To determine what this doc_id does:
1. Go to Instagram in browser
2. Open Network tab
3. Navigate to a profile
4. Find a GraphQL request with this doc_id
5. Check what data it returns in the Response tab

## 📋 Common Doc ID Patterns (These change frequently):

```
Profile Data: Usually returns user object with bio, counts, etc.
Media Data: Usually returns edges array with posts
Story Data: Usually returns reels/stories
Follower Data: Usually returns follower/following lists
```

## 🎯 Multiple Doc ID Strategy

Since you need different data types, I'll update the scraper to support multiple doc_ids for comprehensive scraping.