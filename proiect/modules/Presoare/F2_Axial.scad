// Common transverse dimensions in mm for F2 and the coaxial trial.
function presser_drum_x()=507;
function presser_drum_length()=1400-2*presser_drum_x();
function presser_journal_end()=presser_drum_x()+10;
function presser_belt_x()=[for(i=[0:4]) 510+80*i];
function presser_belt_width()=60;
