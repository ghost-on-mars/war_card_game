#June 9 2026
import pygame
import random
import time

deck=[]
vcounter=0
scounter=0
card_txt=open("carddata.txt","r")
value=(card_txt.readline().rstrip("\n")).split(',') #reads the values from the text file seperated bt the commas
suits=(card_txt.readline()).split(',') #reads the suits from the text file seperated bt the commas
card_txt.close()

for scounter in range(len(suits)):
    vcounter=0 
    for vcounter in range(len(value)): #loops through the values for the suit
        deck.append(suits[scounter]+value[vcounter])

#timer
class alarm:
    def __init__(self):
        self.alarm = False
        self.alarm_value = 0
        self.alarm_time = pygame.time.get_ticks()
    
    #sets timer to start counting down 
    def setAlarm(self, time):
        self.alarm = True
        self.alarm_value = time 
        self.alarm_time = pygame.time.get_ticks()
        
    #checks if the alarm is finished
    def finished(self): 
        current_time = pygame.time.get_ticks()
        if self.alarm and current_time - self.alarm_time > self.alarm_value:
            self.alarm_time = current_time #resets it
            self.alarm = False  
            return True
        else:
            return False 
        
#card sprites        
class playCard(pygame.sprite.Sprite):
    def __init__(self, w, h, y, card, y_speed, winner, war_pos):
        super().__init__()
        self.w=w
        self.h=h
        self.y=y
        self.y_speed=y_speed
        self.winner= winner
        self.war_pos= war_pos

        self.image=card
        self.rect = card.get_rect(center=(w/2, self.y))
        self.top_left_x=self.rect.x #gets the x at the start
        
    def update(self, action):
        if action=='return': #for when the cards need to return to their spot
            if self.y==170: #aka its on the top
                if self.rect.x<self.top_left_x:
                    self.rect.x+=5
            else:
                if self.rect.x>self.top_left_x:
                    self.rect.x-=5

        elif action=='remove':
            #removes the cards that started the war, since if the previous winner is 
            #different than the current winner they go to the wrong discard pile
            if self.rect.x==self.top_left_x and self.war_pos=='none':
                    self.kill() 
        else:
            if self.winner =='lost':
                #moves them until they reach the right position
                if self.rect.x <= (self.w/2)+85:
                    self.rect.x+=3
                if self.rect.y >= 15:
                    self.rect.y-=self.y_speed

            if self.winner=='won':  
                #moves them until they reach the right position
                if self.rect.x >= (self.w/2)-160:
                    self.rect.x-=3
                if self.rect.y <= self.h-110:
                    self.rect.y+=self.y_speed

            if self.winner=='none': 
                #spreads them to the side for war
                if self.y==170: 
                    if self.rect.x>=self.top_left_x+self.war_pos:
                        self.rect.x-=5
                else:
                    if self.rect.x<=self.top_left_x+self.war_pos:
                        self.rect.x+=5

class main:
    def __init__(self,w,h, deck):
        pygame.init()
        self.w = w
        self.h = h
        self.screen = pygame.display.set_mode((self.w,self.h))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption('War')

        #setup for the lists of cards
        self.shuffled_deck=(self.shuffle(deck))
        self.p_discard=[]
        self.o_discard=[]
        self.p_deck=self.shuffled_deck[0:26]
        self.o_deck=self.shuffled_deck[26:53]
        self.war_pile=[]
        
        #text and fonts
        self.small_font =pygame.font.SysFont('Arial', 20)
        self.w_txt = self.small_font.render('', True, 'white')
        self.p_disc_txt=self.small_font.render(str(len(self.p_discard))+' cards', True, 'white')
        self.p_deck_txt=self.small_font.render(str(len(self.p_deck))+' cards', True, 'white')
        self.o_disc_txt=self.small_font.render(str(len(self.o_discard))+' cards', True, 'white')
        self.o_deck_txt=self.small_font.render(str(len(self.o_deck))+' cards', True, 'white')

        #for testing war
        #self.p_deck[1]=('HEARTS2')
        #self.o_deck[1]=('HEARTS2')
        #self.p_deck[5]=('HEARTS12')
        #self.o_deck[5]=('HEARTS12')
  
        self.top_img = pygame.image.load('TOP.jpg').convert_alpha()

        #timers
        self.show_delay = alarm()
        self.move_delay = alarm()
        self.war_delay=alarm()
        self.shuffle_delay=alarm()

        #card groups
        self.playedgroup = pygame.sprite.Group()
        self.war_cards = pygame.sprite.Group()

        #other variables
        self.multi_wars=1
        self.war_start=0
        self.clicked=1
        self.move_pause=0

        self.winner=''
        self.p_yspeed=0
        self.o_yspeed=0
        self.hide_o_deck=False

    #adds the cards to the winners pile
    def discard(self, winner, card_to_check):
        
        if card_to_check==0:
            #makes the sprites
            self.p_playedsprite=playCard(self.w, self.h, self.h-170, pygame.image.load(self.p_deck[0]+'.jpg').convert_alpha(), self.p_yspeed, self.winner, 'none')
            self.playedgroup.add(self.p_playedsprite)
            self.o_playedsprite=playCard(self.w, self.h, 170, pygame.image.load(self.o_deck[0]+'.jpg').convert_alpha(), self.o_yspeed, self.winner, 'none')    
            #doesnt add o_playedsprite to the group becuase it will be added later after a delay
         
        if card_to_check!=0: #if this is discarding after a war
            winner.extend(self.war_pile) #adds the cards from the war to the winners discard
            self.playedgroup.update('remove') #removes the cards that started the war

            #adds the top cards from the war to played_group so they can be moved later
            p_warcard=playCard(self.w, self.h, self.h-170, pygame.image.load(self.war_pile[-6]+'.jpg').convert_alpha(), self.p_yspeed, self.winner, 'none')
            o_warcard=playCard(self.w, self.h, 170, pygame.image.load(self.war_pile[-1]+'.jpg').convert_alpha(), self.o_yspeed, self.winner,'none')
            self.playedgroup.add(o_warcard)
            self.playedgroup.add(p_warcard)
            #self.clicked=1

        else: #if this wasnt discarding after a war 
            if self.p_deck[0]!=self.o_deck[0]: #if its not a war
                winner.append(self.p_deck[0]) #adds the top card of the players deck to the winners discard
                winner.append(self.o_deck[0]) #adds the top card of the opponents deck
                #removes the top card from both decks
                self.p_deck.pop(0)
                self.o_deck.pop(0)
            self.move_delay.setAlarm(800) #delays the cards moving to the discard piles
        #updates the text
        self.p_deck_txt=self.small_font.render(str(len(self.p_deck))+' cards', True, 'white')

    def compare(self, p_card, o_card):
        
        if int(p_card.split('S')[-1]) > int(o_card.split('S')[-1]):
            self.winner='won'
            self.p_yspeed=2
            self.o_yspeed=5
            return self.p_discard
        
        elif int(p_card.split('S')[-1]) < int(o_card.split('S')[-1]):
            self.winner='lost'
            self.p_yspeed=5
            self.o_yspeed=2
            return self.o_discard
        
        if int(p_card.split('S')[-1]) == int(o_card.split('S')[-1]):
            self.war_start=1
            self.war_delay.setAlarm(800+(400*self.multi_wars))#sets the delay for starting the war
            self.winner='none'
            return([])
        
    def shuffle(self, cards):
        random.shuffle(cards)
        return(cards)
    
    def reshuffleDeck(self, text, x, y):
        self.shuffle_delay.setAlarm(1000)
        self.move_pause=0 #resets it until the timer finishes

        #if its the first time in the loop reshuffling (if its a war the shuffle counter is at 2 during the first loop)
        if self.shuffle_counter==1 or (self.war_start!=0 and self.shuffle_counter==2): 
            self.w_txt = self.small_font.render((text+' shuffling discard pile'), True, 'white') #updates the text

        else: #after a delay from when the text updated, it does everything else
            if x==237: #x=237 for the players discard
                self.p_deck.extend(self.shuffle(self.p_discard))#shuffles the discard and adds that to the deck
                self.p_discard=[] #clears the discard 
            else:
                self.o_deck.extend(self.shuffle(self.o_discard))
                self.o_discard=[]

            #deletes the sprites in the selected discard pile
            for sprite in self.playedgroup:
                if sprite.rect.x==x or sprite.rect.y==y:
                    sprite.kill() 
            
            #updates the text
            self.p_disc_txt=self.small_font.render(str(len(self.p_discard))+' cards', True, 'white')
            self.o_disc_txt=self.small_font.render(str(len(self.o_discard))+' cards', True, 'white')
            self.p_deck_txt=self.small_font.render(str(len(self.p_deck))+' cards', True, 'white')
            self.o_deck_txt=self.small_font.render(str(len(self.o_deck))+' cards', True, 'white')

            #resets the movement timer
            self.move_delay.setAlarm(500)
            
    def start(self):
        self.running = True
        while self.running:
            self.handle_events()
            self.draw()
            self.update()
            self.clock.tick(60)  #limits it to 60 FPS 
            if self.war_start>0: #whenever war_start>0 it runs war
                self.war()
        pygame.quit()

    def draw(self):
        self.screen.fill("black") 
        
        #text showing the winner or if theres a war
        winner_rect = self.w_txt.get_rect(center=(self.w/2, self.h/2))
        self.screen.blit(self.w_txt, winner_rect)
    
        #player setup
        if len(self.p_deck)>=1: #only shows if its not out of cards
            self.p_deckrect=self.top_img.get_rect(center=(self.w/2, self.h-60))
            self.screen.blit(self.top_img, self.p_deckrect)
        
        p_disc_rect=self.p_disc_txt.get_rect(bottomright=(200,self.h-10))
        self.screen.blit(self.p_disc_txt, p_disc_rect)

        p_deck_rect=self.p_deck_txt.get_rect(bottomleft=(self.w-330,self.h-10))
        self.screen.blit(self.p_deck_txt, p_deck_rect)
        
        #opponent setup
        if len(self.o_deck)>=1 or self.hide_o_deck== False: #hide_o_deck is set to True after the the delay for the card being played
            o_deck_rect=self.top_img.get_rect(center=(self.w/2, 60))
            self.screen.blit(self.top_img, o_deck_rect)

        o_disc_rect=self.o_disc_txt.get_rect(topleft=(self.w-200,10))
        self.screen.blit(self.o_disc_txt, o_disc_rect)

        o_deck_amt=self.o_deck_txt.get_rect(topright=(330,10))
        self.screen.blit(self.o_deck_txt, o_deck_amt)

        #draws the played cards
        if self.clicked>=1: 
            self.playedgroup.draw(self.screen)

        #only draws the war cards if there's a war
        if self.war_start>=1: 
            self.war_cards.draw(self.screen)

        #once the delay for moving the cards is up it updates
        if self.move_delay.finished():
            self.move_pause=1
            
        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.clicked==1: #to prevent double clicks
                    if self.p_deckrect.collidepoint(event.pos): 
                        self.clicked+=1 #goes up by 1 so it cant be clicked again yet
                        self.move_pause=0
                        self.w_txt = self.small_font.render('', True, 'white') #changes the text back to blank
                        self.shuffle_delay.setAlarm(2000)
                        self.shuffle_counter=1

                        if len(self.p_deck)>0 and len(self.o_deck)>0: #only if no reshuffles are needed
                            winner=self.compare(self.p_deck[0], self.o_deck[0]) #gets the winner
                            self.discard(winner, 0)

                        self.show_delay.setAlarm(500) #to delay the opponent showing their card for a little

                        #updates player's deck text
                        self.p_deck_txt=self.small_font.render(str(len(self.p_deck))+' cards', True, 'white')
                        
            if event.type == pygame.QUIT:
                self.running = False

    def war(self):
        p_total=(len(self.p_discard)+len(self.p_deck))
        o_total=(len(self.o_discard)+len(self.o_deck))
        if self.multi_wars==1:
            amt_needed=5
        else:
            amt_needed=4
            
        #if player doesn't have enough cards for war  
        if len(self.p_deck)<amt_needed and self.war_start<2: #the <2 is so it only checks if theres enough before theyve been played #(len(self.war_pile)<(8*self.multi_wars+2) #if the cards arent already played
            if p_total<amt_needed and self.shuffle_delay.finished():

                #if the opponent also doesn't have enough
                if o_total<amt_needed: 
                    if o_total>p_total:#if they have more overall  
                        win_str=' but you have less, so you lose'
                    elif o_total<p_total:#if you have more overall
                        win_str=' but your opponent has less, so you win!'
                    else:
                        win_str=' and you have the same amount left over, so its a tie'
                    self.w_txt = self.small_font.render("You both don't have enough cards for war,"+win_str, True, 'white') 
                    self.hide_o_deck= True #hides the deck
                else: #if its just you with not enough
                    self.w_txt = self.small_font.render("You don't have enough cards for war, you lose!", True, 'white')  
                #self.clicked=0 # resets clicked so after losing you cant click the card again 

            #if you can reshuffle
            elif self.shuffle_delay.finished() and self.shuffle_counter<=4: 
                self.reshuffleDeck("You don't have enough cards for war,", 237, 395)
                if len(self.o_deck)<amt_needed: #if opponent is also out
                     self.reshuffleDeck("You both don't have enough cards for war,", 486, 14)
                self.shuffle_counter+=1
                self.shuffle_delay.setAlarm(1000)
        
        #if just the opponent doesnt have enough for war
        elif (len(self.o_deck)<amt_needed and self.shuffle_counter<=4) and self.war_start<2: #<4 is cause if it reshuffled both earlier it gets stuck here
            if o_total<amt_needed:
                self.w_txt = self.small_font.render("Your opponent doesn't have enough cards for war, you win!", True, 'white')
                self.clicked=2 
            elif self.shuffle_delay.finished() and self.shuffle_counter<=3:#if player reshuffled first
                self.reshuffleDeck("Your opponent doesn't have enough cards for war,", 486, 14)
                self.shuffle_counter+=1
                self.shuffle_delay.setAlarm(1000)

        #the actual war part. if theres been no shufle shuffle_counter is at 2, and it reaches 5 after a delay
        elif self.shuffle_counter==2 or self.shuffle_counter>=5: 

            #moves them back then does discard
            if self.war_start==4: 
                self.war_cards.update('return') #makes them return to their original positions
                if self.war_delay.finished(): 
                    self.discard(self.disc_arg, 4*self.multi_wars)
                    #updates the text
                    self.p_disc_txt=self.small_font.render(str(len(self.p_discard))+' cards', True, 'white')
                    self.o_disc_txt=self.small_font.render(str(len(self.o_discard))+' cards', True, 'white')

                    #resets everything
                    self.multi_wars=1    
                    self.war_start=0
                    self.shuffle_delay.setAlarm(1000)
                    self.shuffle_counter=1
                    self.war_pile=[] #empties the war pile
                    self.war_cards.empty() #empties the images for the next war

            #spreads them to the side
            if self.war_start==2:
                #updates their card total as they spread them
                self.p_deck_txt=self.small_font.render(str(len(self.p_deck))+' cards', True, 'white') 
                self.o_deck_txt=self.small_font.render(str(len(self.o_deck))+' cards', True, 'white')
                #spreads them to the side
                self.war_cards.update('')
                #after the timer, which is a few seconds after theyre spread
                if self.war_delay.finished(): 
                    self.war_delay.setAlarm(500) #sets the timer for returning to their spot
                    self.disc_arg=self.compare(self.war_pile[-6], self.war_pile[-1]) #gets the winner's discard pile (the argument used in discard)
                    self.war_start+=1 #updates it so it cant keep looping

                    if self.winner=='none': #if there is a second war
                        self.multi_wars+=1
                        self.w_txt = self.small_font.render('Another war!', True, 'white')
                        self.war_start=1 #goes back to the beginning so it can draw more cards
                        self.shuffle_delay.setAlarm(1000)
                    else: #otherwise just shows the winner
                        self.w_txt = self.small_font.render(('Player '+ self.winner), True, 'white')

            #after the timer is up
            if self.war_delay.finished():
                if self.war_start==1:
                    #adds the cards being played to the pile
                    self.war_pile.extend((self.p_deck[0:amt_needed]+ self.o_deck[0:amt_needed])) 

                    #removes the cards being played from the decks
                    self.p_deck[0:amt_needed]=[]
                    self.o_deck[0:amt_needed]=[]

                    #sets these to the top card image to start
                    img=self.top_img
                    img2=self.top_img
                    for i in range(4):
                        if i ==3: #on the last card changes to the image of the next card
                            img=pygame.image.load(self.war_pile[-6]+'.jpg').convert_alpha() 
                            img2=pygame.image.load(self.war_pile[-1]+'.jpg').convert_alpha()
                        o_warcard=playCard(self.w, self.h, self.h-170, img, 'none', 'none', ((10*(i+1))+((self.multi_wars-1)*40)))
                        p_warcard=playCard(self.w, self.h, 170, img2, 'none', 'none', -((10*(i+1))+((self.multi_wars-1)*40)))
                        self.war_cards.add(o_warcard)
                        self.war_cards.add(p_warcard)
                    self.war_delay.setAlarm(800) #sets the timer for how long until updating the text
                    self.clicked=2 #so you cnat click during the war

                self.war_start+=1
                if self.war_start==4: #sets a new timer when its 4
                    self.war_delay.setAlarm(300+(self.multi_wars*200))
        
    def update(self):
        if self.shuffle_delay.finished():
            if self.shuffle_counter>2: #once the shuffle delay is finished and it has looped twice
                self.clicked=1#so it doesnt move the cards yet
            #if you're out of cards
            if len(self.p_deck)==0: 
                #if opponent also needs to reshuffle and you're not fully out
                if len(self.o_deck)==0 and len(self.p_discard)!=0: 
                    #if opponent can reshuffle
                    if len(self.o_discard)!=0:
                        self.reshuffleDeck("You both are out of cards,", 486, 14)
                        self.reshuffleDeck("You both are out of cards,", 237, 395)
                    else: #if opponent is fully out but you can reshuffle
                        self.w_txt = self.small_font.render("Your opponent is out of cards, you win!", True, 'white') 
                        self.clicked=2

                #if you're fully out of cards
                elif len(self.p_discard)==0: 
                    self.w_txt = self.small_font.render('You lose!', True, 'white')
                    #if opponent is also fully out of cards
                    if len(self.o_discard)==0: 
                        self.w_txt = self.small_font.render("You both are out of cards, it's a tie", True, 'white') 
                else: #if you just need to reshuffle
                    self.reshuffleDeck("Your deck is out of cards,", 237, 395)

            #if just the opponent is out
            elif len(self.o_deck)==0:
                if len(self.o_discard)==0:  #if theyre fully out
                    self.w_txt = self.small_font.render('You win!', True, 'white') 
                    self.clicked=2
                else:
                    self.reshuffleDeck("Your opponent's deck is out of cards,", 486, 14)

            self.shuffle_counter+=1
            if self.war_start==1:
                self.shuffle_counter=2 #resets it
            
        #delay for showing the opponents card
        if self.show_delay.finished():
            self.playedgroup.add(self.o_playedsprite)
            self.hide_o_deck=True #does this after the opponents card is played
            self.o_deck_txt=self.small_font.render(str(len(self.o_deck))+' cards', True, 'white') #updates opponents edck text once ots played
            
            if self.war_start==0: #if there isnt a war it says the winner
                self.w_txt = self.small_font.render(('Player '+ self.winner), True, 'white')
            else: #if there is a war
                self.w_txt = self.small_font.render('War!', True, 'white')
                #updates the text before they place teh rest of the war cards
                if (len(self.p_deck)-1)>0: # if its over 0 so it doesnt accidentally show -1 cards
                    self.p_deck_txt=self.small_font.render(str(len(self.p_deck)-1)+' cards', True, 'white')
                    self.o_deck_txt=self.small_font.render(str(len(self.o_deck)-1)+' cards', True, 'white')
     
        if self.move_pause==1 and self.war_start==0: #once the timer for them to move is up (and theres no war)
            self.playedgroup.update('')
            if len(self.playedgroup)>0: #only does it if its not empty
                top_card=self.playedgroup.sprites()[-1]
                #once the top card is in the discard pile
                if (top_card.rect.x==237 and (top_card.rect.y==395 or top_card.rect.y==392)) or (top_card.rect.x==486 and (top_card.rect.y==14 or top_card.rect.y==10)):
                    if self.war_start==0:
                        self.clicked=1 #resets it to 1 only once it reaches its position, that way you cant play a new card before the cards are finished moving
 
                    #updates text 
                    self.p_disc_txt=self.small_font.render(str(len(self.p_discard))+' cards', True, 'white')
                    self.o_disc_txt=self.small_font.render(str(len(self.o_discard))+' cards', True, 'white')
                    self.move_pause=0 #resets it

r1 = main(800, 500, deck)
r1.start()
